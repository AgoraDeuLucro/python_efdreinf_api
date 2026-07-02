from lxml import etree

from .lote import (
    CdRespostaLote,
    OcorrenciaEvento,
    ProtocoloLote,
    RetornoEventoLote,
    RetornoLote,
)


def _texto(elem, tag: str, default=None):
    filho = elem.find(f".//{tag}")
    if filho is not None and filho.text:
        return filho.text.strip()
    # Fallback para XML com namespace: `.find()` (ElementPath) nao suporta o predicado
    # `local-name()`, portanto usa-se `.xpath()`.
    for filho in elem.xpath(f".//*[local-name()='{tag}']"):
        if filho.text:
            return filho.text.strip()
    return default


def _parse_cd_resposta(xml_bytes: bytes) -> CdRespostaLote:
    raiz = etree.fromstring(xml_bytes)
    cd = _texto(raiz, "cdResposta")
    if cd is None:
        return CdRespostaLote.ERRO_INTERNO
    try:
        return CdRespostaLote(int(cd))
    except ValueError:
        return CdRespostaLote.ERRO_INTERNO


def parse_protocolo_lote(xml_bytes: bytes) -> ProtocoloLote:
    raiz = etree.fromstring(xml_bytes)
    protocolo = (
        _texto(raiz, "numeroProtocolo")
        or _texto(raiz, "nrProtocolo")
        or _texto(raiz, "protocoloEnvio")
        or ""
    )
    return ProtocoloLote(
        numero_protocolo=protocolo,
        cd_resposta=_parse_cd_resposta(xml_bytes),
        xml_bruto=xml_bytes,
    )


def parse_retorno_lote(xml_bytes: bytes) -> RetornoLote:
    raiz = etree.fromstring(xml_bytes)
    protocolo = (
        _texto(raiz, "numeroProtocolo")
        or _texto(raiz, "nrProtocolo")
        or ""
    )
    eventos = []
    for evt in raiz.iter():
        if evt.tag.endswith("evento") or evt.tag.endswith("retornoEvento"):
            id_evt = evt.get("Id") or _texto(evt, "idEvento") or _texto(evt, "Id")
            if not id_evt:
                continue
            nr_recibo = _texto(evt, "nrRecibo") or _texto(evt, "nrRecArqBase")
            ocorrencias = []
            for occ in evt.iter():
                if occ.tag.endswith("ocorrencia") or occ.tag.endswith("Ocorrencia"):
                    ocorrencias.append(
                        OcorrenciaEvento(
                            codigo=_texto(occ, "codigo") or _texto(occ, "codResp") or "",
                            descricao=_texto(occ, "descricao") or _texto(occ, "dscResp") or "",
                            tipo=_texto(occ, "tipo"),
                            localizacao=_texto(occ, "localizacao"),
                        )
                    )
            eventos.append(
                RetornoEventoLote(
                    id_evento=id_evt,
                    nr_recibo=nr_recibo,
                    ocorrencias=ocorrencias,
                )
            )
    return RetornoLote(
        numero_protocolo=protocolo,
        cd_resposta=_parse_cd_resposta(xml_bytes),
        eventos=eventos,
        xml_bruto=xml_bytes,
    )
