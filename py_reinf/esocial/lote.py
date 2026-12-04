"""Montagem do lote de eventos eSocial (EnvioLoteEventos)."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import IntEnum
from typing import Callable

from lxml import etree

from py_reinf.xml_utils import add_texto, serializar_xml

from .config import (
    MAX_EVENTOS_POR_LOTE,
    MAX_TAMANHO_SOAP_BYTES,
    NAMESPACE_ENVIO_LOTE,
)
from .envelope import IdeEmpregador
from .exceptions import ESocialQuantidadeEventosExcedidaError, ESocialPrecedenciaError
from .eventos.base import EventoBase
from .precedencia import ordenar_por_precedencia, validar_grupo_unico


class CdRespostaLote(IntEnum):
    """Codigos de resposta de recepcao/processamento (subconjunto usual)."""

    SUCESSO = 201
    EM_PROCESSAMENTO = 101
    ERRO_SERVIDOR = 301


@dataclass
class ProtocoloLote:
    """Protocolo retornado na recepcao do lote."""

    numero_protocolo: str
    cd_resposta: int
    desc_resposta: str | None
    xml_bruto: bytes


@dataclass
class OcorrenciaEvento:
    """Ocorrencia de validacao de um evento."""

    codigo: str
    descricao: str
    tipo: str | None = None
    localizacao: str | None = None


@dataclass
class RetornoEventoLote:
    """Resultado de processamento de um evento no lote."""

    id_evento: str
    cd_resposta: int | None
    nr_recibo: str | None
    ocorrencias: list[OcorrenciaEvento] = field(default_factory=list)


@dataclass
class RetornoLote:
    """Retorno de consulta ao processamento do lote."""

    numero_protocolo: str
    cd_resposta: int
    desc_resposta: str | None
    eventos: list[RetornoEventoLote]
    xml_bruto: bytes


class LoteBuilder:
    """Constroi o XML ``eSocial``/``envioLoteEventos`` com eventos assinados.

    Args:
        eventos: Eventos a incluir (maximo 50, mesmo grupo).
        ide_empregador: Identificacao do empregador do lote.
        ide_transmissor: Identificacao do transmissor (certificado).
        respeitar_precedencia: Se True, ordena por categoria.

    Raises:
        ESocialQuantidadeEventosExcedidaError: Se houver mais de 50 eventos.
        ESocialPrecedenciaError: Se misturar grupos.

    Documentação:
        Manual eSocial v1.16 §7.5.
    """

    def __init__(
        self,
        eventos: list[EventoBase],
        ide_empregador: IdeEmpregador,
        ide_transmissor: IdeEmpregador,
        respeitar_precedencia: bool = True,
    ):
        if len(eventos) > MAX_EVENTOS_POR_LOTE:
            raise ESocialQuantidadeEventosExcedidaError(
                f"Lote com {len(eventos)} eventos excede o maximo de {MAX_EVENTOS_POR_LOTE}."
            )
        self.grupo = validar_grupo_unico(eventos)
        self._eventos = (
            ordenar_por_precedencia(eventos) if respeitar_precedencia else list(eventos)
        )
        self.ide_empregador = ide_empregador
        self.ide_transmissor = ide_transmissor
        self._xml_construido: bytes | None = None

    def construir_xml_assinado(
        self, assinar_fn: Callable[[etree._Element], etree._Element]
    ) -> bytes:
        """Monta, assina cada evento e serializa o lote.

        Args:
            assinar_fn: Funcao que recebe o XML do evento e devolve assinado.

        Returns:
            Bytes do XML do lote (sem Envelope SOAP).

        Raises:
            ESocialQuantidadeEventosExcedidaError: Se o XML exceder 750 KB.

        Documentação:
            Manual eSocial v1.16 §7.5.9.
        """
        if self._xml_construido is not None:
            return self._xml_construido

        raiz = etree.Element("eSocial", nsmap={None: NAMESPACE_ENVIO_LOTE})
        envio = etree.SubElement(raiz, "envioLoteEventos", attrib={"grupo": str(self.grupo)})

        ide_emp = etree.SubElement(envio, "ideEmpregador")
        add_texto(ide_emp, "tpInsc", self.ide_empregador.tp_insc, obrigatorio=True)
        add_texto(ide_emp, "nrInsc", self.ide_empregador.nr_insc, obrigatorio=True)

        ide_tr = etree.SubElement(envio, "ideTransmissor")
        add_texto(ide_tr, "tpInsc", self.ide_transmissor.tp_insc, obrigatorio=True)
        add_texto(ide_tr, "nrInsc", self.ide_transmissor.nr_insc, obrigatorio=True)

        eventos_el = etree.SubElement(envio, "eventos")
        for evento in self._eventos:
            xml_evento = evento.montar_xml()
            xml_assinado = assinar_fn(xml_evento)
            wrapper = etree.SubElement(eventos_el, "evento", Id=evento.id_evento)
            wrapper.append(xml_assinado)

        xml_final = serializar_xml(raiz, com_declaracao=True)
        if len(xml_final) > MAX_TAMANHO_SOAP_BYTES:
            raise ESocialQuantidadeEventosExcedidaError(
                f"Lote com {len(xml_final)} bytes excede o limite SOAP de "
                f"{MAX_TAMANHO_SOAP_BYTES} (erro 612)."
            )
        self._xml_construido = xml_final
        return xml_final
