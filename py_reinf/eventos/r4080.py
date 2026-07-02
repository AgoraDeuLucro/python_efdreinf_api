"""R-4080 - Retencao no Recebimento.

Fonte: R-4080-evt4080RetencaoRecebimento-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtRetRec" (o nome "evt4080RetencaoRecebimento" e
usado apenas como sufixo do namespace/nome de arquivo do XSD).

O XSD nao possui bloco de escolha inclusao/alteracao/exclusao: apos ideEvento/ideContri, o proprio
elemento "ideEstab" (unico, minOccurs="1" maxOccurs="1") concentra toda a informacao especifica do
evento, por isso e usado aqui como `tag_info`.

Nota de implementacao: os campos "indRetif", "nrRecibo" (opcional) e "perApur" de ideEvento ja
sao suportados nativamente por ``py_reinf.envelope.IdeEvento`` (campos `ind_retif`, `nr_recibo`,
`per_apur`) -- basta preenche-los ao construir o `IdeEvento` passado para este evento.
"""

from dataclasses import dataclass, field

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class InfoProcRet:
    tp_proc_ret: int  # 1|2
    nr_proc_ret: str
    cod_susp: str | None = None
    vlr_base_susp_ir: str | None = None
    vlr_nir: str | None = None
    vlr_dep_ir: str | None = None


@dataclass
class InfoRec:
    dt_fg: str
    vlr_bruto: str
    vlr_base_ir: str
    vlr_ir: str
    observ: str | None = None
    info_proc_ret: list[InfoProcRet] = field(default_factory=list)


@dataclass
class IdeRend:
    nat_rend: str
    observ: str | None = None
    info_rec: list[InfoRec] = field(default_factory=list)


@dataclass
class IdeFont:
    cnpj_font: str
    ide_rend: list[IdeRend] = field(default_factory=list)


@dataclass
class IdeEstab:
    tp_insc_estab: int  # 1 (unico valor permitido no XSD deste evento)
    nr_insc_estab: str
    ide_font: IdeFont


@registrar("R-4080")
@dataclass
class EventoR4080(EventoBase):
    codigo = "R-4080"
    nome_evento = "evt4080RetencaoRecebimento"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtRetRec"
    tag_info = "ideEstab"
    categoria = EventoCategoria.PERIODICO

    ide_estab: IdeEstab | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if self.ide_estab is None:
            return
        add_texto(elemento_info, "tpInscEstab", self.ide_estab.tp_insc_estab, obrigatorio=True)
        add_texto(elemento_info, "nrInscEstab", self.ide_estab.nr_insc_estab, obrigatorio=True)
        self._montar_ide_font(elemento_info, self.ide_estab.ide_font)

    @classmethod
    def _montar_ide_font(cls, pai: etree._Element, ide_font: IdeFont) -> None:
        ide_font_el = etree.SubElement(pai, "ideFont")
        add_texto(ide_font_el, "cnpjFont", ide_font.cnpj_font, obrigatorio=True)
        for rend in ide_font.ide_rend:
            ide_rend_el = etree.SubElement(ide_font_el, "ideRend")
            add_texto(ide_rend_el, "natRend", rend.nat_rend, obrigatorio=True)
            add_texto(ide_rend_el, "observ", rend.observ)
            for rec in rend.info_rec:
                info_rec_el = etree.SubElement(ide_rend_el, "infoRec")
                add_texto(info_rec_el, "dtFG", rec.dt_fg, obrigatorio=True)
                add_texto(info_rec_el, "vlrBruto", rec.vlr_bruto, obrigatorio=True)
                add_texto(info_rec_el, "vlrBaseIR", rec.vlr_base_ir, obrigatorio=True)
                add_texto(info_rec_el, "vlrIR", rec.vlr_ir, obrigatorio=True)
                add_texto(info_rec_el, "observ", rec.observ)
                for proc_ret in rec.info_proc_ret:
                    ipr = etree.SubElement(info_rec_el, "infoProcRet")
                    add_texto(ipr, "tpProcRet", proc_ret.tp_proc_ret, obrigatorio=True)
                    add_texto(ipr, "nrProcRet", proc_ret.nr_proc_ret, obrigatorio=True)
                    add_texto(ipr, "codSusp", proc_ret.cod_susp)
                    add_texto(ipr, "vlrBaseSuspIR", proc_ret.vlr_base_susp_ir)
                    add_texto(ipr, "vlrNIR", proc_ret.vlr_nir)
                    add_texto(ipr, "vlrDepIR", proc_ret.vlr_dep_ir)

