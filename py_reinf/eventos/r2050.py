"""R-2050 - Comercializacao da Producao Rural.

Fonte: R-2050-evtInfoProdRural-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtComProd" (o nome "evtInfoProdRural" e
usado apenas como sufixo do namespace/nome de arquivo do XSD).

O evento nao possui o padrao de escolha inclusao/alteracao/exclusao: e um evento "flat"
com um unico bloco "ideEstab" (obrigatorio, cardinalidade 1) contendo a lista "tipoCom"
(1..4), que por sua vez contem a lista opcional "infoProc" (0..50).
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
    cod_susp: str | None = None
    vlr_cp_susp: str | None = None
    vlr_rat_susp: str | None = None
    vlr_senar_susp: str | None = None


@dataclass
class TipoCom:
    ind_com: int  # 1, 7, 8 ou 9
    vlr_rec_bruta: str
    info_proc: list[InfoProc] = field(default_factory=list)  # 0..50


@dataclass
class IdeEstab:
    tp_insc_estab: int  # 1
    nr_insc_estab: str
    vlr_rec_bruta_total: str
    vlr_cp_apur: str
    vlr_rat_apur: str
    vlr_senar_apur: str
    vlr_cp_susp_total: str | None = None
    vlr_rat_susp_total: str | None = None
    vlr_senar_susp_total: str | None = None
    tipo_com: list[TipoCom] = field(default_factory=list)  # obrigatorio: 1..4 itens


@registrar("R-2050")
@dataclass
class EventoR2050(EventoBase):
    codigo = "R-2050"
    nome_evento = "evtInfoProdRural"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtComProd"
    tag_info = "infoComProd"
    categoria = EventoCategoria.PERIODICO

    ide_estab: IdeEstab | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if self.ide_estab is None:
            return
        ie = etree.SubElement(elemento_info, "ideEstab")
        add_texto(ie, "tpInscEstab", self.ide_estab.tp_insc_estab, obrigatorio=True)
        add_texto(ie, "nrInscEstab", self.ide_estab.nr_insc_estab, obrigatorio=True)
        add_texto(ie, "vlrRecBrutaTotal", self.ide_estab.vlr_rec_bruta_total, obrigatorio=True)
        add_texto(ie, "vlrCPApur", self.ide_estab.vlr_cp_apur, obrigatorio=True)
        add_texto(ie, "vlrRatApur", self.ide_estab.vlr_rat_apur, obrigatorio=True)
        add_texto(ie, "vlrSenarApur", self.ide_estab.vlr_senar_apur, obrigatorio=True)
        add_texto(ie, "vlrCPSuspTotal", self.ide_estab.vlr_cp_susp_total)
        add_texto(ie, "vlrRatSuspTotal", self.ide_estab.vlr_rat_susp_total)
        add_texto(ie, "vlrSenarSuspTotal", self.ide_estab.vlr_senar_susp_total)
        for tc in self.ide_estab.tipo_com:
            tc_elem = etree.SubElement(ie, "tipoCom")
            add_texto(tc_elem, "indCom", tc.ind_com, obrigatorio=True)
            add_texto(tc_elem, "vlrRecBruta", tc.vlr_rec_bruta, obrigatorio=True)
            for ip in tc.info_proc:
                ip_elem = etree.SubElement(tc_elem, "infoProc")
                add_texto(ip_elem, "tpProc", ip.tp_proc, obrigatorio=True)
                add_texto(ip_elem, "nrProc", ip.nr_proc, obrigatorio=True)
                add_texto(ip_elem, "codSusp", ip.cod_susp)
                add_texto(ip_elem, "vlrCPSusp", ip.vlr_cp_susp)
                add_texto(ip_elem, "vlrRatSusp", ip.vlr_rat_susp)
                add_texto(ip_elem, "vlrSenarSusp", ip.vlr_senar_susp)
