from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lxml import etree

from .config import NAMESPACE_BASE, Ambiente
from .xml_utils import add_texto

if TYPE_CHECKING:
    from .eventos.base import EventoBase


@dataclass
class IdeEvento:
    """Identificacao do evento (bloco `ideEvento`).

    O conteudo de `ideEvento` varia conforme a categoria do evento, segundo os XSDs
    oficiais v2.1.2:

    - Eventos "tabela"/cadastrais (R-1000, R-1050, R-1070) e R-9000 (exclusao): apenas
      `tp_amb`, `proc_emi`, `ver_proc`.
    - Eventos periodicos (R-2010, R-2020, R-2030, R-2040, R-2050, R-2055, R-2060,
      R-4010, R-4020, R-4040, R-4080): `ind_retif`, `nr_recibo` (se retificacao),
      `per_apur`, `tp_amb`, `proc_emi`, `ver_proc`.
    - Eventos de fechamento/reabertura (R-2098, R-2099, R-4099): `per_apur`, `tp_amb`,
      `proc_emi`, `ver_proc` (sem indicativo de retificacao).
    - R-3010 (espetaculo desportivo): `ind_retif`, `nr_recibo` (se retificacao),
      `dt_apuracao` (data, nao periodo), `tp_amb`, `proc_emi`, `ver_proc`.

    Os campos extras sao opcionais e omitidos do XML quando `None`; cada classe de
    evento e responsavel por preencher apenas os campos aplicaveis ao seu leiaute. A
    ordem de emissao no XML segue sempre: indRetif, nrRecibo, perApur, dtApuracao,
    tpAmb, procEmi, verProc (ordem exigida pelo `xs:sequence` do XSD; per_apur e
    dt_apuracao sao mutuamente exclusivos entre os eventos existentes).
    """

    tp_amb: Ambiente
    proc_emi: int
    ver_proc: str
    ind_retif: int | None = None  # 1=Original, 2=Retificacao
    nr_recibo: str | None = None  # numero do recibo do arquivo a ser retificado
    per_apur: str | None = None  # periodo de apuracao (AAAA-MM)
    dt_apuracao: str | None = None  # data de apuracao (AAAA-MM-DD) -- usado por R-3010


@dataclass
class IdeContribuinte:
    tp_insc: int
    nr_insc: str


class EnvelopeEvento:
    """Monta envelope REINF > evt{Nome} > ideEvento/ideContri/info{Nome}."""

    def montar(self, evento: EventoBase) -> etree._Element:
        namespace = f"{NAMESPACE_BASE}/{evento.nome_evento}/{evento.versao_leiaute}"
        raiz = etree.Element("Reinf", nsmap={None: namespace})
        # Atributo "id" em minusculo, conforme xs:attribute dos XSDs oficiais dos eventos
        # (distinto do atributo "Id" maiusculo usado no wrapper <evento> do lote assincrono).
        evt = etree.SubElement(raiz, evento.tag_evento, attrib={"id": evento.id_evento})

        ide_evt = evento.ide_evento
        ide_evento = etree.SubElement(evt, "ideEvento")
        add_texto(ide_evento, "indRetif", ide_evt.ind_retif)
        add_texto(ide_evento, "nrRecibo", ide_evt.nr_recibo)
        add_texto(ide_evento, "perApur", ide_evt.per_apur)
        add_texto(ide_evento, "dtApuracao", ide_evt.dt_apuracao)
        add_texto(ide_evento, "tpAmb", int(ide_evt.tp_amb), obrigatorio=True)
        add_texto(ide_evento, "procEmi", ide_evt.proc_emi, obrigatorio=True)
        add_texto(ide_evento, "verProc", ide_evt.ver_proc, obrigatorio=True)

        ide_contri = etree.SubElement(evt, "ideContri")
        add_texto(ide_contri, "tpInsc", evento.ide_contri.tp_insc, obrigatorio=True)
        add_texto(ide_contri, "nrInsc", evento.ide_contri.nr_insc, obrigatorio=True)
        evento.montar_conteudo_ide_contri(ide_contri)

        if evento.tag_info:
            info = etree.SubElement(evt, evento.tag_info)
            evento.montar_conteudo_especifico(info)
        # Quando `tag_info` e None (ex.: R-2030/R-2040), nao ha elemento "info{Nome}"
        # separado -- todo o conteudo ja foi montado dentro de ideContri via
        # `montar_conteudo_ide_contri`, e `montar_conteudo_especifico` deve ser um no-op.

        return raiz
