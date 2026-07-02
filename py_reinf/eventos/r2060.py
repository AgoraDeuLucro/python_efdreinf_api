"""R-2060 - Contribuicao Previdenciaria sobre a Receita Bruta (CPRB).

Fonte: R-2060-evtInfoCPRB-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtCPRB" (o nome "evtInfoCPRB" e usado
apenas como sufixo do namespace/nome de arquivo do XSD).

O evento nao possui o padrao de escolha inclusao/alteracao/exclusao: e um evento "flat"
com um unico bloco "ideEstab" (obrigatorio) contendo a lista "tipoCod" (1..unbounded),
que por sua vez contem as listas opcionais "tipoAjuste" (0..unbounded) e "infoProc"
(0..50).
"""

from dataclasses import dataclass, field

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class InfoProc:
    tp_proc: int  # 1 ou 2
    nr_proc: str
    vlr_cprb_susp: str
    cod_susp: str | None = None


@dataclass
class TipoAjuste:
    tp_ajuste: int  # 0 ou 1
    cod_ajuste: int  # 1 a 11
    vlr_ajuste: str
    desc_ajuste: str
    dt_ajuste: str  # AAAA-MM


@dataclass
class TipoCod:
    cod_ativ_econ: str
    vlr_rec_bruta_ativ: str
    vlr_exc_rec_bruta: str
    vlr_adic_rec_bruta: str
    vlr_bc_cprb: str
    vlr_cprb_apur: str | None = None
    tipo_ajuste: list[TipoAjuste] = field(default_factory=list)
    info_proc: list[InfoProc] = field(default_factory=list)  # 0..50


@dataclass
class IdeEstab:
    tp_insc_estab: int  # 1 ou 4
    nr_insc_estab: str
    vlr_rec_bruta_total: str
    vlr_cp_apur_total: str
    vlr_cprb_susp_total: str | None = None
    tipo_cod: list[TipoCod] = field(default_factory=list)  # obrigatorio: >= 1 item


@registrar("R-2060")
@dataclass
class EventoR2060(EventoBase):
    codigo = "R-2060"
    nome_evento = "evtInfoCPRB"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtCPRB"
    tag_info = "infoCPRB"
    categoria = EventoCategoria.PERIODICO

    ide_estab: IdeEstab | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if self.ide_estab is None:
            return
        ie = etree.SubElement(elemento_info, "ideEstab")
        add_texto(ie, "tpInscEstab", self.ide_estab.tp_insc_estab, obrigatorio=True)
        add_texto(ie, "nrInscEstab", self.ide_estab.nr_insc_estab, obrigatorio=True)
        add_texto(ie, "vlrRecBrutaTotal", self.ide_estab.vlr_rec_bruta_total, obrigatorio=True)
        add_texto(ie, "vlrCPApurTotal", self.ide_estab.vlr_cp_apur_total, obrigatorio=True)
        add_texto(ie, "vlrCPRBSuspTotal", self.ide_estab.vlr_cprb_susp_total)
        for tc in self.ide_estab.tipo_cod:
            tc_elem = etree.SubElement(ie, "tipoCod")
            add_texto(tc_elem, "codAtivEcon", tc.cod_ativ_econ, obrigatorio=True)
            add_texto(tc_elem, "vlrRecBrutaAtiv", tc.vlr_rec_bruta_ativ, obrigatorio=True)
            add_texto(tc_elem, "vlrExcRecBruta", tc.vlr_exc_rec_bruta, obrigatorio=True)
            add_texto(tc_elem, "vlrAdicRecBruta", tc.vlr_adic_rec_bruta, obrigatorio=True)
            add_texto(tc_elem, "vlrBcCPRB", tc.vlr_bc_cprb, obrigatorio=True)
            add_texto(tc_elem, "vlrCPRBapur", tc.vlr_cprb_apur)
            for ta in tc.tipo_ajuste:
                ta_elem = etree.SubElement(tc_elem, "tipoAjuste")
                add_texto(ta_elem, "tpAjuste", ta.tp_ajuste, obrigatorio=True)
                add_texto(ta_elem, "codAjuste", ta.cod_ajuste, obrigatorio=True)
                add_texto(ta_elem, "vlrAjuste", ta.vlr_ajuste, obrigatorio=True)
                add_texto(ta_elem, "descAjuste", ta.desc_ajuste, obrigatorio=True)
                add_texto(ta_elem, "dtAjuste", ta.dt_ajuste, obrigatorio=True)
            for ip in tc.info_proc:
                ip_elem = etree.SubElement(tc_elem, "infoProc")
                add_texto(ip_elem, "tpProc", ip.tp_proc, obrigatorio=True)
                add_texto(ip_elem, "nrProc", ip.nr_proc, obrigatorio=True)
                add_texto(ip_elem, "codSusp", ip.cod_susp)
                add_texto(ip_elem, "vlrCPRBSusp", ip.vlr_cprb_susp, obrigatorio=True)
