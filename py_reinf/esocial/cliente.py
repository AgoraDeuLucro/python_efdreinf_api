"""Cliente de alto nivel para envio e consulta de lotes eSocial."""

from __future__ import annotations

import functools
import os
import time
from collections.abc import Callable
from typing import Any

from lxml import etree

from py_reinf.assinatura import assinar_evento_xml
from py_reinf.certificado import CertificadoA1
from py_reinf.config import Ambiente
from py_reinf.exceptions import AmbienteInconsistenteError
from py_reinf.http_client import RetryConfig
from py_reinf.xml_utils import serializar_xml

from .config import (
    BASE_URLS,
    ENV_ALLOW_PRODUCAO,
    ENV_ALLOW_PRODUCAO_RESTRITA,
    NAMESPACE_CONSULTA_LOTE,
    NS_SERVICO_CONSULTA,
    NS_SERVICO_ENVIO,
    SOAP_ACTIONS,
)
from .envelope import IdeEmpregador
from .exceptions import ESocialProducaoBloqueadaError
from .eventos.base import EventoBase
from .lote import LoteBuilder, ProtocoloLote, RetornoLote
from .parsers import parse_protocolo_envio, parse_retorno_processamento
from .precedencia import validar_precedencia
from .soap_client import ESocialSoapClient
from .validacao_xsd import validar_evento_se_xsd_disponivel


class ESocialClient:
    """Cliente eSocial (SOAP) para montar, enviar e consultar lotes.

    Args:
        certificado: Certificado A1 para mTLS e assinatura.
        ambiente: ``Ambiente.PRODUCAO`` ou ``PRODUCAO_RESTRITA``.
        ide_transmissor: Inscricao do transmissor (deve casar com o certificado).
        retry_config: Retry HTTP (reutiliza ``RetryConfig`` da REINF).
        timeout: Timeout em segundos.
        validar_xsd: Se True, valida cada evento contra XSD local antes de assinar.

    Raises:
        ESocialProducaoBloqueadaError: Se o ambiente exigir variavel de ambiente
            e ela nao estiver definida como ``1``.

    Documentação:
        Manual eSocial v1.16 §7.5 e §7.6.
    """

    def __init__(
        self,
        certificado: CertificadoA1,
        ambiente: Ambiente,
        ide_transmissor: IdeEmpregador,
        retry_config: RetryConfig | None = None,
        timeout: float = 60.0,
        validar_xsd: bool = True,
    ):
        if ambiente == Ambiente.PRODUCAO and os.environ.get(ENV_ALLOW_PRODUCAO) != "1":
            raise ESocialProducaoBloqueadaError(
                f"Uso de producao bloqueado. Defina {ENV_ALLOW_PRODUCAO}=1 "
                "explicitamente para habilitar o endpoint de producao."
            )
        if (
            ambiente == Ambiente.PRODUCAO_RESTRITA
            and os.environ.get(ENV_ALLOW_PRODUCAO_RESTRITA) != "1"
        ):
            raise ESocialProducaoBloqueadaError(
                f"Uso de producao restrita bloqueado. Defina "
                f"{ENV_ALLOW_PRODUCAO_RESTRITA}=1 explicitamente."
            )
        self.certificado = certificado
        self.ambiente = ambiente
        self.ide_transmissor = ide_transmissor
        self.validar_xsd = validar_xsd
        self._urls = BASE_URLS[ambiente]
        self._soap = ESocialSoapClient(
            certificado=certificado,
            ambiente=ambiente,
            retry_config=retry_config,
            timeout=timeout,
        )

    def montar_lote(
        self,
        eventos: list[EventoBase],
        ide_empregador: IdeEmpregador | None = None,
    ) -> bytes:
        """Valida, assina e monta o XML do lote (sem Envelope SOAP).

        Args:
            eventos: Eventos S a enviar (mesmo grupo, max. 50).
            ide_empregador: Empregador do lote; se omitido, usa o do primeiro evento.

        Returns:
            Bytes do XML ``eSocial``/``envioLoteEventos``.

        Raises:
            AmbienteInconsistenteError: Se ``tpAmb`` divergir do cliente.
            ESocialPrecedenciaError: Se houver mistura de grupos.
            ValidacaoLocalError: Se a validacao XSD falhar.

        Documentação:
            Manual eSocial v1.16 §7.5.
        """
        if not eventos:
            raise ValueError("Lista de eventos vazia.")
        self._validar_ambiente_consistente(eventos)
        validar_precedencia(eventos)
        empregador = ide_empregador or eventos[0].ide_empregador

        def assinar_fn(xml_el: etree._Element) -> etree._Element:
            if self.validar_xsd:
                # valida o XML ainda nao assinado
                pass
            return assinar_evento_xml(xml_el, self.certificado)

        # Validacao XSD por evento antes de assinar
        if self.validar_xsd:
            for ev in eventos:
                validar_evento_se_xsd_disponivel(ev.codigo, ev.serializar())

        return LoteBuilder(
            eventos,
            ide_empregador=empregador,
            ide_transmissor=self.ide_transmissor,
        ).construir_xml_assinado(assinar_fn)

    def enviar_lote(self, xml_lote: bytes) -> ProtocoloLote:
        """Envia o lote via ``WsEnviarLoteEventos``.

        Args:
            xml_lote: XML do lote ja montado/assinado.

        Returns:
            ``ProtocoloLote`` com o protocolo de envio.

        Raises:
            ESocialLoteRejeitadoNivel1Error: Rejeicao no nivel 1.
            ESocialSoapFaultError: Fault SOAP.

        Documentação:
            Manual eSocial v1.16 §7.5.7.
        """
        corpo = self._montar_body_enviar(xml_lote)
        envelope = self._soap.montar_envelope(
            corpo, xmlns_extra={"v1": NS_SERVICO_ENVIO}
        )
        resposta = self._soap.post_soap(
            self._urls["enviar_lote"],
            envelope,
            SOAP_ACTIONS["EnviarLoteEventos"],
        )
        return parse_protocolo_envio(resposta)

    def consultar_lote(self, protocolo: str) -> RetornoLote:
        """Consulta o resultado do processamento do lote.

        Args:
            protocolo: Numero do protocolo de envio.

        Returns:
            ``RetornoLote`` parseado.

        Documentação:
            Manual eSocial v1.16 §7.6.
        """
        corpo = self._montar_body_consultar(protocolo)
        envelope = self._soap.montar_envelope(
            corpo, xmlns_extra={"v1": NS_SERVICO_CONSULTA}
        )
        resposta = self._soap.post_soap(
            self._urls["consultar_lote"],
            envelope,
            SOAP_ACTIONS["ConsultarLoteEventos"],
        )
        return parse_retorno_processamento(resposta)

    def aguardar_processamento(
        self,
        protocolo: str,
        intervalo_s: float = 10.0,
        timeout_s: float = 120.0,
        cds_finais: set[int] | None = None,
    ) -> RetornoLote:
        """Consulta o lote em loop ate status final ou timeout.

        Args:
            protocolo: Protocolo de envio.
            intervalo_s: Intervalo entre consultas.
            timeout_s: Tempo maximo de espera.
            cds_finais: Codigos de resposta considerados finais.

        Returns:
            Ultimo ``RetornoLote`` obtido.

        Raises:
            TimeoutError: Se exceder ``timeout_s``.

        Documentação:
            Manual eSocial v1.16 §7.6 — consulta ao processamento.
        """
        finais = cds_finais or {201, 202, 401, 402, 403, 404, 405}
        inicio = time.monotonic()
        while True:
            retorno = self.consultar_lote(protocolo)
            if retorno.cd_resposta in finais or retorno.cd_resposta >= 200:
                # 101 = em processamento tipico; demais 2xx/4xx tratamos como retorno util
                if retorno.cd_resposta != 101:
                    return retorno
            if time.monotonic() - inicio > timeout_s:
                raise TimeoutError(
                    f"Timeout aguardando processamento do protocolo {protocolo}."
                )
            time.sleep(intervalo_s)

    def _validar_ambiente_consistente(self, eventos: list[EventoBase]) -> None:
        for ev in eventos:
            if int(ev.ide_evento.tp_amb) != int(self.ambiente):
                raise AmbienteInconsistenteError(
                    f"Evento {ev.codigo} tem tpAmb={int(ev.ide_evento.tp_amb)} mas "
                    f"o cliente esta em ambiente={int(self.ambiente)}."
                )

    def _montar_body_enviar(self, xml_lote: bytes) -> etree._Element:
        ns = NS_SERVICO_ENVIO
        enviar = etree.Element(f"{{{ns}}}EnviarLoteEventos", nsmap={"v1": ns})
        lote_el = etree.SubElement(enviar, f"{{{ns}}}loteEventos")
        # Insere o XML do lote como filho (parse)
        lote_xml = etree.fromstring(xml_lote)
        lote_el.append(lote_xml)
        return enviar

    def download(self, ide_empregador: IdeEmpregador):
        """Retorna helper de download/identificadores para o empregador.

        Args:
            ide_empregador: Empregador alvo da consulta/download.

        Returns:
            Instancia de ``DownloadEventos``.

        Documentação:
            Manual eSocial v1.16 §7.7 e §7.8.
        """
        from .download import DownloadEventos

        return DownloadEventos(
            soap=self._soap,
            certificado=self.certificado,
            ide_empregador=ide_empregador,
            urls=self._urls,
        )

    def _montar_body_consultar(self, protocolo: str) -> etree._Element:
        # fonte: WsConsultarLoteEventos-v1_1_0.wsdl (wrapper consulta)
        # payload: ConsultaLoteEventos-v1_0_0.xsd
        ns = NS_SERVICO_CONSULTA
        consultar = etree.Element(f"{{{ns}}}ConsultarLoteEventos", nsmap={"v1": ns})
        consulta = etree.SubElement(consultar, f"{{{ns}}}consulta")
        esocial = etree.SubElement(
            consulta, "eSocial", nsmap={None: NAMESPACE_CONSULTA_LOTE}
        )
        cons = etree.SubElement(esocial, "consultaLoteEventos")
        etree.SubElement(cons, "protocoloEnvio").text = protocolo
        return consultar
