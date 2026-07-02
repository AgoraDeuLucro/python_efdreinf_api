"""R-2055 - Aquisicao de Producao Rural.

Fonte: R-2055-evt2055AquisicaoProdRural-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtAqProd".

O evento nao possui o padrao de escolha inclusao/alteracao/exclusao: e um evento "flat"
com um unico bloco "ideEstabAdquir" (obrigatorio), que contem "ideProdutor"
(obrigatorio), que por sua vez contem a lista "detAquis" (1..6), cada um com a lista
opcional "infoProcJud" (0..50).
"""

from dataclasses import dataclass, field

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class InfoProcJud:
    nr_proc_jud: str
    cod_susp: str | None = None
    vlr_cp_n_ret: str | None = None
    vlr_rat_n_ret: str | None = None
    vlr_senar_n_ret: str | None = None


@dataclass
class DetAquis:
    ind_aquis: int  # 1 a 7
    vlr_bruto: str
    vlr_cp_desc_pr: str
    vlr_rat_desc_pr: str
    vlr_senar_desc: str
    info_proc_jud: list[InfoProcJud] = field(default_factory=list)  # 0..50


@dataclass
class IdeProdutor:
    tp_insc_prod: int  # 1 ou 2
    nr_insc_prod: str
    ind_opc_cp: str | None = None  # "S"
    det_aquis: list[DetAquis] = field(default_factory=list)  # obrigatorio: 1..6 itens


@dataclass
class IdeEstabAdquir:
    tp_insc_adq: int  # 1 ou 3
    nr_insc_adq: str
    ide_produtor: IdeProdutor


@registrar("R-2055")
@dataclass
class EventoR2055(EventoBase):
    codigo = "R-2055"
    nome_evento = "evt2055AquisicaoProdRural"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtAqProd"
    tag_info = "infoAquisProd"
    categoria = EventoCategoria.PERIODICO

    ide_estab_adquir: IdeEstabAdquir | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if self.ide_estab_adquir is None:
            return
        ea = etree.SubElement(elemento_info, "ideEstabAdquir")
        add_texto(ea, "tpInscAdq", self.ide_estab_adquir.tp_insc_adq, obrigatorio=True)
        add_texto(ea, "nrInscAdq", self.ide_estab_adquir.nr_insc_adq, obrigatorio=True)
        prod = self.ide_estab_adquir.ide_produtor
        ip = etree.SubElement(ea, "ideProdutor")
        add_texto(ip, "tpInscProd", prod.tp_insc_prod, obrigatorio=True)
        add_texto(ip, "nrInscProd", prod.nr_insc_prod, obrigatorio=True)
        add_texto(ip, "indOpcCP", prod.ind_opc_cp)
        for da in prod.det_aquis:
            da_elem = etree.SubElement(ip, "detAquis")
            add_texto(da_elem, "indAquis", da.ind_aquis, obrigatorio=True)
            add_texto(da_elem, "vlrBruto", da.vlr_bruto, obrigatorio=True)
            add_texto(da_elem, "vlrCPDescPR", da.vlr_cp_desc_pr, obrigatorio=True)
            add_texto(da_elem, "vlrRatDescPR", da.vlr_rat_desc_pr, obrigatorio=True)
            add_texto(da_elem, "vlrSenarDesc", da.vlr_senar_desc, obrigatorio=True)
            for pj in da.info_proc_jud:
                pj_elem = etree.SubElement(da_elem, "infoProcJud")
                add_texto(pj_elem, "nrProcJud", pj.nr_proc_jud, obrigatorio=True)
                add_texto(pj_elem, "codSusp", pj.cod_susp)
                add_texto(pj_elem, "vlrCPNRet", pj.vlr_cp_n_ret)
                add_texto(pj_elem, "vlrRatNRet", pj.vlr_rat_n_ret)
                add_texto(pj_elem, "vlrSenarNRet", pj.vlr_senar_n_ret)
