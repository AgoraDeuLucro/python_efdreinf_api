"""R-4040 - Pagamentos/Creditos a Beneficiarios Nao Identificados.

Fonte: R-4040-evt4040PagtoBenefNaoIdentificado-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtBenefNId" (o nome "evt4040PagtoBenefNaoIdentificado"
e usado apenas como sufixo do namespace/nome de arquivo do XSD).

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
class InfoPgto:
    dt_fg: str
    vlr_base_ir: str
    descr: str
    vlr_liq: str | None = None
    vlr_ir: str | None = None
    dt_escr_cont: str | None = None
    info_proc_ret: list[InfoProcRet] = field(default_factory=list)


@dataclass
class IdeNat:
    nat_rend: str
    info_pgto: list[InfoPgto] = field(default_factory=list)


@dataclass
class IdeEstab:
    tp_insc_estab: int  # 1 (unico valor permitido no XSD deste evento)
    nr_insc_estab: str
    ide_evt_adic: str | None = None
    ide_nat: list[IdeNat] = field(default_factory=list)


@registrar("R-4040")
@dataclass
class EventoR4040(EventoBase):
    codigo = "R-4040"
    nome_evento = "evt4040PagtoBenefNaoIdentificado"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtBenefNId"
    tag_info = "ideEstab"
    categoria = EventoCategoria.PERIODICO

    ide_estab: IdeEstab | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if self.ide_estab is None:
            return
        add_texto(elemento_info, "tpInscEstab", self.ide_estab.tp_insc_estab, obrigatorio=True)
        add_texto(elemento_info, "nrInscEstab", self.ide_estab.nr_insc_estab, obrigatorio=True)
        add_texto(elemento_info, "ideEvtAdic", self.ide_estab.ide_evt_adic)
        for nat in self.ide_estab.ide_nat:
            self._montar_ide_nat(elemento_info, nat)

    @classmethod
    def _montar_ide_nat(cls, pai: etree._Element, nat: IdeNat) -> None:
        ide_nat_el = etree.SubElement(pai, "ideNat")
        add_texto(ide_nat_el, "natRend", nat.nat_rend, obrigatorio=True)
        for pgto in nat.info_pgto:
            cls._montar_info_pgto(ide_nat_el, pgto)

    @classmethod
    def _montar_info_pgto(cls, pai: etree._Element, pgto: InfoPgto) -> None:
        info_pgto_el = etree.SubElement(pai, "infoPgto")
        add_texto(info_pgto_el, "dtFG", pgto.dt_fg, obrigatorio=True)
        add_texto(info_pgto_el, "vlrLiq", pgto.vlr_liq)
        add_texto(info_pgto_el, "vlrBaseIR", pgto.vlr_base_ir, obrigatorio=True)
        add_texto(info_pgto_el, "vlrIR", pgto.vlr_ir)
        add_texto(info_pgto_el, "dtEscrCont", pgto.dt_escr_cont)
        add_texto(info_pgto_el, "descr", pgto.descr, obrigatorio=True)
        for proc_ret in pgto.info_proc_ret:
            ipr = etree.SubElement(info_pgto_el, "infoProcRet")
            add_texto(ipr, "tpProcRet", proc_ret.tp_proc_ret, obrigatorio=True)
            add_texto(ipr, "nrProcRet", proc_ret.nr_proc_ret, obrigatorio=True)
            add_texto(ipr, "codSusp", proc_ret.cod_susp)
            add_texto(ipr, "vlrBaseSuspIR", proc_ret.vlr_base_susp_ir)
            add_texto(ipr, "vlrNIR", proc_ret.vlr_nir)
            add_texto(ipr, "vlrDepIR", proc_ret.vlr_dep_ir)

