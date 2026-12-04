"""Consulta de identificadores e download de eventos (WsConsultar / WsSolicitar)."""

from __future__ import annotations

from dataclasses import dataclass, field

from lxml import etree

from py_reinf.assinatura import assinar_evento_xml
from py_reinf.certificado import CertificadoA1
from py_reinf.xml_utils import add_texto, serializar_xml

from .config import (
    MAX_ITENS_DOWNLOAD,
    NAMESPACE_CONSULTA_IDENT_EMPREGADOR,
    NAMESPACE_CONSULTA_IDENT_TABELA,
    NAMESPACE_CONSULTA_IDENT_TRABALHADOR,
    NAMESPACE_DOWNLOAD_POR_ID,
    NAMESPACE_DOWNLOAD_POR_RECIBO,
    NS_SERVICO_DOWNLOAD,
    NS_SERVICO_IDENT,
    SOAP_ACTIONS,
    SOAP_BODY_PARAM_DOWNLOAD,
    SOAP_BODY_PARAM_IDENT,
)
from .envelope import IdeEmpregador
from .exceptions import ESocialQuantidadeEventosExcedidaError
from .soap_client import ESocialSoapClient


@dataclass
class IdentificadorEvento:
    """Identificador retornado pela consulta."""

    id_evento: str
    nr_recibo: str | None = None


@dataclass
class RetornoIdentificadores:
    """Resultado da consulta de identificadores."""

    cd_resposta: int
    desc_resposta: str | None
    qtde_total: int
    dh_ultimo_evt: str | None
    identificadores: list[IdentificadorEvento] = field(default_factory=list)
    xml_bruto: bytes = b""


@dataclass
class EventoBaixado:
    """XML de um evento obtido via download."""

    id_evento: str | None
    nr_recibo: str | None
    xml_evento: bytes


def _texto(elem: etree._Element, tag: str, default=None):
    for filho in elem.xpath(f".//*[local-name()='{tag}']"):
        if filho.text and filho.text.strip():
            return filho.text.strip()
    return default


def parse_retorno_identificadores(xml_bytes: bytes) -> RetornoIdentificadores:
    """Parseia o retorno de ConsultarIdentificadoresEventos*.

    Args:
        xml_bytes: Resposta SOAP/XML.

    Returns:
        ``RetornoIdentificadores`` com ate 50 itens.

    Documentação:
        Manual eSocial v1.16 §7.7.17.
    """
    raiz = etree.fromstring(xml_bytes)
    cd = _texto(raiz, "cdResposta")
    desc = _texto(raiz, "descResposta")
    qtde = _texto(raiz, "qtdeTotEvtsConsulta") or "0"
    dh = _texto(raiz, "dhUltimoEvtRetornado")
    itens: list[IdentificadorEvento] = []
    for ide in raiz.xpath(".//*[local-name()='identificadorEvt']"):
        itens.append(
            IdentificadorEvento(
                id_evento=_texto(ide, "id") or "",
                nr_recibo=_texto(ide, "nrRec"),
            )
        )
    return RetornoIdentificadores(
        cd_resposta=int(cd) if cd and str(cd).isdigit() else -1,
        desc_resposta=desc,
        qtde_total=int(qtde) if str(qtde).isdigit() else 0,
        dh_ultimo_evt=dh,
        identificadores=itens,
        xml_bruto=xml_bytes,
    )


def parse_retorno_download(xml_bytes: bytes) -> list[EventoBaixado]:
    """Extrai os XMLs dos eventos do retorno de download.

    Args:
        xml_bytes: Resposta SOAP/XML de SolicitarDownloadEventos*.

    Returns:
        Lista de ``EventoBaixado``.

    Documentação:
        Manual eSocial v1.16 §7.8.14.
    """
    raiz = etree.fromstring(xml_bytes)
    resultado: list[EventoBaixado] = []
    for arquivo in raiz.xpath(".//*[local-name()='arquivo']"):
        id_evt = _texto(arquivo, "id") or arquivo.get("Id")
        nr_rec = _texto(arquivo, "nrRec")
        # conteudo pode ser o proprio evento eSocial aninhado
        filhos = []
        for c in arquivo:
            if not isinstance(c.tag, str):
                continue
            local = etree.QName(c).localname
            if local in {"eSocial", "evt", "retornoEvento"} or "evt" in local.lower():
                filhos.append(c)
        if not filhos:
            # pega qualquer filho elemento de negocio
            filhos = [c for c in arquivo if isinstance(c.tag, str)]
        xml_evt = etree.tostring(filhos[0], encoding="UTF-8") if filhos else etree.tostring(
            arquivo, encoding="UTF-8"
        )
        resultado.append(
            EventoBaixado(id_evento=id_evt, nr_recibo=nr_rec, xml_evento=xml_evt)
        )
    # Fallback: tags evento com Id
    if not resultado:
        for evt in raiz.xpath(".//*[local-name()='eSocial']"):
            resultado.append(
                EventoBaixado(
                    id_evento=None,
                    nr_recibo=None,
                    xml_evento=etree.tostring(evt, encoding="UTF-8"),
                )
            )
    return resultado


class DownloadEventos:
    """Orquestra consulta de identificadores e solicitacao de download.

    Args:
        soap: Cliente SOAP ja autenticado.
        certificado: Certificado A1 (assinatura das mensagens de consulta).
        ide_empregador: Empregador alvo.
        urls: Dict com chaves ``consultar_identificadores`` e ``solicitar_download``.

    Documentação:
        Manual eSocial v1.16 §7.7 e §7.8.
    """

    def __init__(
        self,
        soap: ESocialSoapClient,
        certificado: CertificadoA1,
        ide_empregador: IdeEmpregador,
        urls: dict[str, str],
    ):
        self.soap = soap
        self.certificado = certificado
        self.ide_empregador = ide_empregador
        self.urls = urls

    def consultar_identificadores_empregador(
        self, tp_evt: str, per_apur: str
    ) -> RetornoIdentificadores:
        """Consulta identificadores de eventos do empregador.

        Args:
            tp_evt: Tipo do evento (ex.: ``S-1000``).
            per_apur: Periodo de apuracao (AAAA-MM).

        Returns:
            Identificadores (ate 50).

        Documentação:
            Manual eSocial v1.16 §7.7.9.
        """
        payload = self._montar_consulta_empregador(tp_evt, per_apur)
        return self._enviar_consulta(
            payload,
            "ConsultarIdentificadoresEventosEmpregador",
            "consultaEventosEmpregador",
        )

    def consultar_identificadores_tabela(
        self,
        tp_evt: str,
        ch_evt: str | None = None,
        dt_ini: str | None = None,
        dt_fim: str | None = None,
    ) -> RetornoIdentificadores:
        """Consulta identificadores de eventos de tabela.

        Args:
            tp_evt: Tipo do evento de tabela.
            ch_evt: Chave do evento (opcional).
            dt_ini: Data/hora inicial.
            dt_fim: Data/hora final.

        Returns:
            Identificadores (ate 50).

        Documentação:
            Manual eSocial v1.16 §7.7.10.
        """
        payload = self._montar_consulta_tabela(tp_evt, ch_evt, dt_ini, dt_fim)
        return self._enviar_consulta(
            payload,
            "ConsultarIdentificadoresEventosTabela",
            "consultaEventosTabela",
        )

    def consultar_identificadores_trabalhador(
        self, cpf_trab: str, dt_ini: str, dt_fim: str
    ) -> RetornoIdentificadores:
        """Consulta identificadores de eventos do trabalhador.

        Args:
            cpf_trab: CPF do trabalhador.
            dt_ini: Data/hora inicial.
            dt_fim: Data/hora final.

        Returns:
            Identificadores (ate 50).

        Documentação:
            Manual eSocial v1.16 §7.7.11.
        """
        payload = self._montar_consulta_trabalhador(cpf_trab, dt_ini, dt_fim)
        return self._enviar_consulta(
            payload,
            "ConsultarIdentificadoresEventosTrabalhador",
            "consultaEventosTrabalhador",
        )

    def baixar_por_id(self, ids: list[str]) -> list[EventoBaixado]:
        """Solicita download dos eventos pelos Ids (1 a 50 por chamada).

        Args:
            ids: Lista de Ids de evento.

        Returns:
            XMLs baixados.

        Raises:
            ESocialQuantidadeEventosExcedidaError: Se ``ids`` estiver vazio ou > 50.

        Documentação:
            Manual eSocial v1.16 §7.8.9.
        """
        if not ids or len(ids) > MAX_ITENS_DOWNLOAD:
            raise ESocialQuantidadeEventosExcedidaError(
                f"Download por Id exige 1..{MAX_ITENS_DOWNLOAD} itens (recebido {len(ids)})."
            )
        resultado: list[EventoBaixado] = []
        for i in range(0, len(ids), MAX_ITENS_DOWNLOAD):
            chunk = ids[i : i + MAX_ITENS_DOWNLOAD]
            payload = self._montar_download_por_id(chunk)
            xml = self._enviar_download(payload, "SolicitarDownloadEventosPorId", "solicitacao")
            resultado.extend(parse_retorno_download(xml))
        return resultado

    def baixar_por_nr_recibo(self, recibos: list[str]) -> list[EventoBaixado]:
        """Solicita download pelos numeros de recibo (1 a 50 por chamada).

        Args:
            recibos: Numeros de recibo.

        Returns:
            XMLs baixados.

        Raises:
            ESocialQuantidadeEventosExcedidaError: Se a lista for invalida.

        Documentação:
            Manual eSocial v1.16 §7.8.10.
        """
        if not recibos or len(recibos) > MAX_ITENS_DOWNLOAD:
            raise ESocialQuantidadeEventosExcedidaError(
                f"Download por recibo exige 1..{MAX_ITENS_DOWNLOAD} itens "
                f"(recebido {len(recibos)})."
            )
        resultado: list[EventoBaixado] = []
        for i in range(0, len(recibos), MAX_ITENS_DOWNLOAD):
            chunk = recibos[i : i + MAX_ITENS_DOWNLOAD]
            payload = self._montar_download_por_recibo(chunk)
            xml = self._enviar_download(
                payload, "SolicitarDownloadEventosPorNrRecibo", "solicitacao"
            )
            resultado.extend(parse_retorno_download(xml))
        return resultado

    def baixar_apos_consulta(
        self, retorno: RetornoIdentificadores, por_recibo: bool = False
    ) -> list[EventoBaixado]:
        """Baixa os eventos a partir de um retorno de identificadores.

        Args:
            retorno: Resultado de consulta de identificadores.
            por_recibo: Se True, usa ``nr_recibo``; senao usa ``id_evento``.

        Returns:
            XMLs dos eventos (em chunks de ate 50).

        Documentação:
            Manual eSocial v1.16 §7.7 + §7.8.
        """
        if por_recibo:
            recibos = [i.nr_recibo for i in retorno.identificadores if i.nr_recibo]
            return self.baixar_por_nr_recibo(recibos) if recibos else []
        ids = [i.id_evento for i in retorno.identificadores if i.id_evento]
        return self.baixar_por_id(ids) if ids else []

    def _enviar_consulta(
        self, payload_assinado: etree._Element, metodo: str, wrapper_local: str
    ) -> RetornoIdentificadores:
        # fonte: WsConsultarIdentificadoresEventos-v1_0_0.wsdl — param por metodo
        ns = NS_SERVICO_IDENT
        body = etree.Element(f"{{{ns}}}{metodo}", nsmap={"v1": ns})
        param_name = SOAP_BODY_PARAM_IDENT[metodo]
        param = etree.SubElement(body, f"{{{ns}}}{param_name}")
        param.append(payload_assinado)
        envelope = self.soap.montar_envelope(body, xmlns_extra={"v1": ns})
        resposta = self.soap.post_soap(
            self.urls["consultar_identificadores"],
            envelope,
            SOAP_ACTIONS[metodo],
        )
        return parse_retorno_identificadores(resposta)

    def _enviar_download(
        self, payload_assinado: etree._Element, metodo: str, _wrapper: str
    ) -> bytes:
        # fonte: WsSolicitarDownloadEventos-v1_0_0.wsdl — elemento "solicitacao"
        ns = NS_SERVICO_DOWNLOAD
        body = etree.Element(f"{{{ns}}}{metodo}", nsmap={"v1": ns})
        param = etree.SubElement(body, f"{{{ns}}}{SOAP_BODY_PARAM_DOWNLOAD}")
        param.append(payload_assinado)
        envelope = self.soap.montar_envelope(body, xmlns_extra={"v1": ns})
        return self.soap.post_soap(
            self.urls["solicitar_download"],
            envelope,
            SOAP_ACTIONS[metodo],
        )

    def _assinar_payload(self, raiz: etree._Element) -> etree._Element:
        return assinar_evento_xml(raiz, self.certificado)

    def _ide_empregador_el(self, pai: etree._Element) -> None:
        ide = etree.SubElement(pai, "ideEmpregador")
        add_texto(ide, "tpInsc", self.ide_empregador.tp_insc, obrigatorio=True)
        add_texto(ide, "nrInsc", self.ide_empregador.nr_insc, obrigatorio=True)

    def _montar_consulta_empregador(self, tp_evt: str, per_apur: str) -> etree._Element:
        raiz = etree.Element(
            "eSocial", nsmap={None: NAMESPACE_CONSULTA_IDENT_EMPREGADOR}
        )
        cons = etree.SubElement(raiz, "consultaIdentificadoresEvts")
        self._ide_empregador_el(cons)
        filtro = etree.SubElement(cons, "consultaEvtsEmpregador")
        add_texto(filtro, "tpEvt", tp_evt, obrigatorio=True)
        add_texto(filtro, "perApur", per_apur, obrigatorio=True)
        return self._assinar_payload(raiz)

    def _montar_consulta_tabela(
        self,
        tp_evt: str,
        ch_evt: str | None,
        dt_ini: str | None,
        dt_fim: str | None,
    ) -> etree._Element:
        raiz = etree.Element("eSocial", nsmap={None: NAMESPACE_CONSULTA_IDENT_TABELA})
        cons = etree.SubElement(raiz, "consultaIdentificadoresEvts")
        self._ide_empregador_el(cons)
        filtro = etree.SubElement(cons, "consultaEvtsTabela")
        add_texto(filtro, "tpEvt", tp_evt, obrigatorio=True)
        add_texto(filtro, "chEvt", ch_evt)
        add_texto(filtro, "dtIni", dt_ini)
        add_texto(filtro, "dtFim", dt_fim)
        return self._assinar_payload(raiz)

    def _montar_consulta_trabalhador(
        self, cpf_trab: str, dt_ini: str, dt_fim: str
    ) -> etree._Element:
        raiz = etree.Element(
            "eSocial", nsmap={None: NAMESPACE_CONSULTA_IDENT_TRABALHADOR}
        )
        cons = etree.SubElement(raiz, "consultaIdentificadoresEvts")
        self._ide_empregador_el(cons)
        filtro = etree.SubElement(cons, "consultaEvtsTrabalhador")
        add_texto(filtro, "cpfTrab", cpf_trab, obrigatorio=True)
        add_texto(filtro, "dtIni", dt_ini, obrigatorio=True)
        add_texto(filtro, "dtFim", dt_fim, obrigatorio=True)
        return self._assinar_payload(raiz)

    def _montar_download_por_id(self, ids: list[str]) -> etree._Element:
        raiz = etree.Element("eSocial", nsmap={None: NAMESPACE_DOWNLOAD_POR_ID})
        download = etree.SubElement(raiz, "download")
        self._ide_empregador_el(download)
        solic = etree.SubElement(download, "solicDownloadEvtsPorId")
        for id_evt in ids:
            add_texto(solic, "id", id_evt, obrigatorio=True)
        return self._assinar_payload(raiz)

    def _montar_download_por_recibo(self, recibos: list[str]) -> etree._Element:
        raiz = etree.Element("eSocial", nsmap={None: NAMESPACE_DOWNLOAD_POR_RECIBO})
        download = etree.SubElement(raiz, "download")
        self._ide_empregador_el(download)
        solic = etree.SubElement(download, "solicDownloadEvtsPorNrRecibo")
        for nr in recibos:
            add_texto(solic, "nrRec", nr, obrigatorio=True)
        return self._assinar_payload(raiz)
