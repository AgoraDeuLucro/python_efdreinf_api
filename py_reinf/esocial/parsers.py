"""Parsers de retornos SOAP/XML do eSocial (envio, consulta e totalizadores)."""

from __future__ import annotations

from dataclasses import dataclass, field

from lxml import etree

from .exceptions import ESocialEventoErroNivel2Error, ESocialLoteRejeitadoNivel1Error
from .lote import OcorrenciaEvento, ProtocoloLote, RetornoEventoLote, RetornoLote


def _texto(elem: etree._Element, tag: str, default=None):
    for filho in elem.xpath(f".//*[local-name()='{tag}']"):
        if filho.text and filho.text.strip():
            return filho.text.strip()
    return default


def parse_protocolo_envio(xml_bytes: bytes) -> ProtocoloLote:
    """Extrai o protocolo de recepcao do lote.

    Args:
        xml_bytes: Resposta SOAP/XML de ``EnviarLoteEventos``.

    Returns:
        ``ProtocoloLote`` com numero, codigo e descricao.

    Raises:
        ESocialLoteRejeitadoNivel1Error: Se o lote for rejeitado no nivel 1.

    Documentação:
        Manual eSocial v1.16 §7.5.10 — RetornoEnvioLoteEventos.
    """
    raiz = etree.fromstring(xml_bytes)
    cd = _texto(raiz, "cdResposta")
    desc = _texto(raiz, "descResposta")
    protocolo = (
        _texto(raiz, "protocoloEnvio")
        or _texto(raiz, "nrProtocolo")
        or _texto(raiz, "numeroProtocolo")
        or ""
    )
    cd_int = int(cd) if cd and str(cd).isdigit() else -1
    # Codigos de rejeicao tipicos de nivel 1 (4xx / 6xx de recepcao)
    if cd_int >= 400:
        raise ESocialLoteRejeitadoNivel1Error(
            f"Lote rejeitado nivel 1: {cd} — {desc}",
            cd_resposta=cd_int,
            desc_resposta=desc,
        )
    return ProtocoloLote(
        numero_protocolo=protocolo,
        cd_resposta=cd_int,
        desc_resposta=desc,
        xml_bruto=xml_bytes,
    )


def parse_retorno_processamento(xml_bytes: bytes) -> RetornoLote:
    """Extrai o retorno de processamento do lote.

    Args:
        xml_bytes: Resposta SOAP/XML de ``ConsultarLoteEventos``.

    Returns:
        ``RetornoLote`` com eventos e ocorrencias.

    Documentação:
        Manual eSocial v1.16 §7.6 — retorno de processamento.
    """
    raiz = etree.fromstring(xml_bytes)
    protocolo = (
        _texto(raiz, "protocoloEnvio")
        or _texto(raiz, "nrProtocolo")
        or _texto(raiz, "numeroProtocolo")
        or ""
    )
    cd = _texto(raiz, "cdResposta")
    desc = _texto(raiz, "descResposta")
    cd_int = int(cd) if cd and str(cd).isdigit() else -1

    eventos: list[RetornoEventoLote] = []
    for evt in raiz.iter():
        if not (isinstance(evt.tag, str) and evt.tag.endswith("evento")):
            # tambem aceita retornoEvento
            if not (isinstance(evt.tag, str) and "retornoEvento" in evt.tag):
                continue
        id_evento = evt.get("Id") or _texto(evt, "Id") or ""
        if not id_evento and evt.getparent() is not None:
            id_evento = evt.getparent().get("Id") or ""
        nr_recibo = _texto(evt, "nrRecibo")
        cd_evt = _texto(evt, "cdResposta")
        ocorrencias: list[OcorrenciaEvento] = []
        for oc in evt.xpath(".//*[local-name()='ocorrencia']"):
            ocorrencias.append(
                OcorrenciaEvento(
                    codigo=_texto(oc, "codigo") or _texto(oc, "cod") or "",
                    descricao=_texto(oc, "descricao") or _texto(oc, "desc") or "",
                    tipo=_texto(oc, "tipo"),
                    localizacao=_texto(oc, "localizacao"),
                )
            )
        if id_evento or nr_recibo or ocorrencias:
            eventos.append(
                RetornoEventoLote(
                    id_evento=id_evento or "",
                    cd_resposta=int(cd_evt) if cd_evt and str(cd_evt).isdigit() else None,
                    nr_recibo=nr_recibo,
                    ocorrencias=ocorrencias,
                )
            )

    return RetornoLote(
        numero_protocolo=protocolo,
        cd_resposta=cd_int,
        desc_resposta=desc,
        eventos=eventos,
        xml_bruto=xml_bytes,
    )


def extrair_ocorrencias_nivel2(retorno: RetornoLote) -> None:
    """Levanta erro se houver eventos com ocorrencias de nivel 2.

    Args:
        retorno: Retorno ja parseado.

    Raises:
        ESocialEventoErroNivel2Error: Se algum evento tiver ocorrencias.

    Documentação:
        Manual eSocial v1.16 — validacoes de nivel 2.
    """
    for evt in retorno.eventos:
        if evt.ocorrencias:
            raise ESocialEventoErroNivel2Error(
                f"Evento {evt.id_evento} com erro nivel 2",
                ocorrencias=evt.ocorrencias,
                id_evento=evt.id_evento,
            )


@dataclass
class TotalizadorS500x:
    """Totalizador S-5001 / S-5002 / S-5003 (por trabalhador)."""

    tipo: str
    id_evento: str | None = None
    cpf_trab: str | None = None
    xml_bruto: bytes | None = None
    campos: dict[str, str] = field(default_factory=dict)


@dataclass
class TotalizadorS501x:
    """Totalizador S-5011 / S-5012 / S-5013 (consolidado do empregador)."""

    tipo: str
    id_evento: str | None = None
    xml_bruto: bytes | None = None
    campos: dict[str, str] = field(default_factory=dict)


_TIPOS_500x = {"S-5001", "S-5002", "S-5003"}
_TIPOS_501x = {"S-5011", "S-5012", "S-5013"}


def parse_totalizadores(xml_bytes: bytes) -> list[TotalizadorS500x | TotalizadorS501x]:
    """Extrai totalizadores embutidos no retorno de processamento.

    Args:
        xml_bytes: XML de retorno contendo tags ``tot`` ou eventos S-50xx.

    Returns:
        Lista de totalizadores tipados.

    Documentação:
        Manual eSocial v1.16 §7.6 — tags ``tot`` com atributo ``tipo``.
    """
    raiz = etree.fromstring(xml_bytes)
    resultado: list[TotalizadorS500x | TotalizadorS501x] = []

    for tot in raiz.xpath(".//*[local-name()='tot']"):
        tipo = tot.get("tipo") or ""
        bruto = etree.tostring(tot, encoding="UTF-8")
        campos = {
            etree.QName(c).localname: (c.text or "").strip()
            for c in tot.iter()
            if isinstance(c.tag, str) and c.text and c.text.strip() and c is not tot
        }
        id_evt = tot.get("Id") or campos.get("Id")
        if tipo in _TIPOS_500x:
            resultado.append(
                TotalizadorS500x(
                    tipo=tipo,
                    id_evento=id_evt,
                    cpf_trab=campos.get("cpfTrab"),
                    xml_bruto=bruto,
                    campos=campos,
                )
            )
        elif tipo in _TIPOS_501x:
            resultado.append(
                TotalizadorS501x(
                    tipo=tipo,
                    id_evento=id_evt,
                    xml_bruto=bruto,
                    campos=campos,
                )
            )

    # Fallback: eventos totalizadores como elementos nomeados
    for tag, tipo in (
        ("evtBasesTrab", "S-5001"),
        ("evtIrrfBenef", "S-5002"),
        ("evtBasesFGTS", "S-5003"),
        ("evtCS", "S-5011"),
        ("evtIrrf", "S-5012"),
        ("evtFGTS", "S-5013"),
    ):
        for el in raiz.xpath(f".//*[local-name()='{tag}']"):
            bruto = etree.tostring(el, encoding="UTF-8")
            campos = {
                etree.QName(c).localname: (c.text or "").strip()
                for c in el.iter()
                if isinstance(c.tag, str) and c.text and c.text.strip()
            }
            if tipo in _TIPOS_500x:
                resultado.append(
                    TotalizadorS500x(
                        tipo=tipo,
                        id_evento=el.get("Id"),
                        cpf_trab=campos.get("cpfTrab"),
                        xml_bruto=bruto,
                        campos=campos,
                    )
                )
            else:
                resultado.append(
                    TotalizadorS501x(
                        tipo=tipo,
                        id_evento=el.get("Id"),
                        xml_bruto=bruto,
                        campos=campos,
                    )
                )

    return resultado
