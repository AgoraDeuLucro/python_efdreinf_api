"""R-4010 - Pagamentos/Creditos a Beneficiario Pessoa Fisica.

Fonte: R-4010-evt4010PagtoBeneficiarioPF-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtRetPF" (o nome "evt4010PagtoBeneficiarioPF" e
usado apenas como sufixo do namespace/nome de arquivo do XSD).

O XSD nao possui bloco de escolha inclusao/alteracao/exclusao: apos ideEvento/ideContri, o proprio
elemento "ideEstab" (unico, minOccurs="1" maxOccurs="1") concentra toda a informacao especifica do
evento, por isso e usado aqui como `tag_info`.

Nota de implementacao: os campos "indRetif", "nrRecibo" (opcional) e "perApur" de ideEvento ja
sao suportados nativamente por ``py_reinf.envelope.IdeEvento`` (campos `ind_retif`, `nr_recibo`,
`per_apur`) -- basta preenche-los ao construir o `IdeEvento` passado para este evento. O
"infoComplContri" opcional dentro de ideContri e montado via o hook `montar_conteudo_ide_contri`
de `EventoBase`.
"""

from dataclasses import dataclass, field

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class InfoComplContri:
    nat_jur: int


@dataclass
class IdeDep:
    cpf_dep: str
    rel_dep: int  # 1|2|3|6|9|10|11|12|99
    descr_dep: str | None = None


@dataclass
class BenefPen:
    cpf_dep: str
    vlr_depen: str


@dataclass
class DetDed:
    ind_tp_deducao: int
    vlr_deducao: str
    info_entid: str | None = None  # "S"|"N"
    nr_insc_prev_comp: str | None = None
    vlr_patroc_funp: str | None = None
    benef_pen: list[BenefPen] = field(default_factory=list)


@dataclass
class RendIsento:
    tp_isencao: int
    vlr_isento: str
    desc_rendimento: str | None = None
    dt_laudo: str | None = None


@dataclass
class BenefPenSusp:
    cpf_dep: str
    vlr_depen_susp: str


@dataclass
class DedSusp:
    ind_tp_deducao: int
    vlr_ded_susp: str | None = None
    benef_pen: list[BenefPenSusp] = field(default_factory=list)


@dataclass
class InfoProcRet:
    tp_proc_ret: int  # 1|2
    nr_proc_ret: str
    cod_susp: str | None = None
    vlr_n_retido: str | None = None
    vlr_dep_jud: str | None = None
    vlr_cmp_ano_cal: str | None = None
    vlr_cmp_ano_ant: str | None = None
    vlr_rend_susp: str | None = None
    ded_susp: list[DedSusp] = field(default_factory=list)


@dataclass
class IdeAdv:
    tp_insc_adv: int  # 1|2
    nr_insc_adv: str
    vlr_adv: str | None = None


@dataclass
class DespProcJud:
    vlr_desp_custas: str
    vlr_desp_advogados: str
    ide_adv: list[IdeAdv] = field(default_factory=list)


@dataclass
class InfoRRA:
    tp_proc_rra: int  # 1|2|3
    ind_orig_rec: int  # 1|2
    qtd_meses_rra: str
    nr_proc_rra: str | None = None
    desc_rra: str | None = None
    cnpj_orig_recurso: str | None = None
    cpf_orig_recurso: str | None = None
    desp_proc_jud: DespProcJud | None = None


@dataclass
class InfoProcJud:
    nr_proc: str
    ind_orig_rec: int  # 1|2
    cnpj_orig_recurso: str | None = None
    cpf_orig_recurso: str | None = None
    desc: str | None = None
    desp_proc_jud: DespProcJud | None = None


@dataclass
class EndExt:
    dsc_lograd: str | None = None
    nr_lograd: str | None = None
    complem: str | None = None
    bairro: str | None = None
    cidade: str | None = None
    estado: str | None = None
    cod_postal: str | None = None
    telef: str | None = None


@dataclass
class InfoPgtoExt:
    ind_nif: int  # 1|2|3
    frm_tribut: str
    nif_benef: str | None = None
    end_ext: EndExt | None = None


@dataclass
class InfoPgto:
    dt_fg: str
    comp_fp: str | None = None
    ind_dec_terc: str | None = None  # "S"
    vlr_rend_bruto: str | None = None
    vlr_rend_trib: str | None = None
    vlr_ir: str | None = None
    ind_rra: str | None = None  # "S"
    ind_fci_scp: int | None = None  # 1|2
    nr_insc_fci_scp: str | None = None
    perc_scp: str | None = None
    ind_jud: str | None = None  # "S"|"N"
    pais_resid_ext: str | None = None
    dt_escr_cont: str | None = None
    observ: str | None = None
    det_ded: list[DetDed] = field(default_factory=list)
    rend_isento: list[RendIsento] = field(default_factory=list)
    info_proc_ret: list[InfoProcRet] = field(default_factory=list)
    info_rra: InfoRRA | None = None
    info_proc_jud: InfoProcJud | None = None
    info_pgto_ext: InfoPgtoExt | None = None


@dataclass
class IdePgto:
    nat_rend: str
    observ: str | None = None
    info_pgto: list[InfoPgto] = field(default_factory=list)


@dataclass
class InfoReemb:
    tp_insc: int  # 1|2
    nr_insc: str
    vlr_reemb: str | None = None
    vlr_reemb_ant: str | None = None


@dataclass
class InfoReembDep:
    tp_insc: int  # 1|2
    nr_insc: str
    vlr_reemb: str | None = None
    vlr_reemb_ant: str | None = None


@dataclass
class InfoDependPl:
    cpf_dep: str
    vlr_saude: str
    info_reemb_dep: list[InfoReembDep] = field(default_factory=list)


@dataclass
class IdeOpSaude:
    nr_insc: str
    vlr_saude: str
    reg_ans: str | None = None
    info_reemb: list[InfoReemb] = field(default_factory=list)
    info_depend_pl: list[InfoDependPl] = field(default_factory=list)


@dataclass
class IdeBenef:
    cpf_benef: str | None = None
    nm_benef: str | None = None
    ide_evt_adic: str | None = None
    ide_dep: list[IdeDep] = field(default_factory=list)
    ide_pgto: list[IdePgto] = field(default_factory=list)
    ide_op_saude: list[IdeOpSaude] = field(default_factory=list)


@dataclass
class IdeEstab:
    tp_insc_estab: int  # 1|2|3
    nr_insc_estab: str
    ide_benef: IdeBenef


@registrar("R-4010")
@dataclass
class EventoR4010(EventoBase):
    codigo = "R-4010"
    nome_evento = "evt4010PagtoBeneficiarioPF"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtRetPF"
    tag_info = "ideEstab"
    categoria = EventoCategoria.PERIODICO

    info_compl_contri: InfoComplContri | None = None
    ide_estab: IdeEstab | None = None

    def montar_conteudo_ide_contri(self, elemento_ide_contri: etree._Element) -> None:
        if self.info_compl_contri is not None:
            icc = etree.SubElement(elemento_ide_contri, "infoComplContri")
            add_texto(icc, "natJur", self.info_compl_contri.nat_jur, obrigatorio=True)

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if self.ide_estab is None:
            return
        add_texto(elemento_info, "tpInscEstab", self.ide_estab.tp_insc_estab, obrigatorio=True)
        add_texto(elemento_info, "nrInscEstab", self.ide_estab.nr_insc_estab, obrigatorio=True)
        self._montar_ide_benef(elemento_info, self.ide_estab.ide_benef)

    @classmethod
    def _montar_ide_benef(cls, pai: etree._Element, benef: IdeBenef) -> None:
        ide_benef_el = etree.SubElement(pai, "ideBenef")
        add_texto(ide_benef_el, "cpfBenef", benef.cpf_benef)
        add_texto(ide_benef_el, "nmBenef", benef.nm_benef)
        add_texto(ide_benef_el, "ideEvtAdic", benef.ide_evt_adic)
        for dep in benef.ide_dep:
            ide_dep_el = etree.SubElement(ide_benef_el, "ideDep")
            add_texto(ide_dep_el, "cpfDep", dep.cpf_dep, obrigatorio=True)
            add_texto(ide_dep_el, "relDep", dep.rel_dep, obrigatorio=True)
            add_texto(ide_dep_el, "descrDep", dep.descr_dep)
        for pgto in benef.ide_pgto:
            ide_pgto_el = etree.SubElement(ide_benef_el, "idePgto")
            add_texto(ide_pgto_el, "natRend", pgto.nat_rend, obrigatorio=True)
            add_texto(ide_pgto_el, "observ", pgto.observ)
            for info in pgto.info_pgto:
                cls._montar_info_pgto(ide_pgto_el, info)
        for op_saude in benef.ide_op_saude:
            cls._montar_ide_op_saude(ide_benef_el, op_saude)

    @classmethod
    def _montar_info_pgto(cls, pai: etree._Element, info: InfoPgto) -> None:
        info_pgto_el = etree.SubElement(pai, "infoPgto")
        add_texto(info_pgto_el, "dtFG", info.dt_fg, obrigatorio=True)
        add_texto(info_pgto_el, "compFP", info.comp_fp)
        add_texto(info_pgto_el, "indDecTerc", info.ind_dec_terc)
        add_texto(info_pgto_el, "vlrRendBruto", info.vlr_rend_bruto)
        add_texto(info_pgto_el, "vlrRendTrib", info.vlr_rend_trib)
        add_texto(info_pgto_el, "vlrIR", info.vlr_ir)
        add_texto(info_pgto_el, "indRRA", info.ind_rra)
        add_texto(info_pgto_el, "indFciScp", info.ind_fci_scp)
        add_texto(info_pgto_el, "nrInscFciScp", info.nr_insc_fci_scp)
        add_texto(info_pgto_el, "percSCP", info.perc_scp)
        add_texto(info_pgto_el, "indJud", info.ind_jud)
        add_texto(info_pgto_el, "paisResidExt", info.pais_resid_ext)
        add_texto(info_pgto_el, "dtEscrCont", info.dt_escr_cont)
        add_texto(info_pgto_el, "observ", info.observ)
        for det in info.det_ded:
            det_ded_el = etree.SubElement(info_pgto_el, "detDed")
            add_texto(det_ded_el, "indTpDeducao", det.ind_tp_deducao, obrigatorio=True)
            add_texto(det_ded_el, "vlrDeducao", det.vlr_deducao, obrigatorio=True)
            add_texto(det_ded_el, "infoEntid", det.info_entid)
            add_texto(det_ded_el, "nrInscPrevComp", det.nr_insc_prev_comp)
            add_texto(det_ded_el, "vlrPatrocFunp", det.vlr_patroc_funp)
            for bp in det.benef_pen:
                bp_el = etree.SubElement(det_ded_el, "benefPen")
                add_texto(bp_el, "cpfDep", bp.cpf_dep, obrigatorio=True)
                add_texto(bp_el, "vlrDepen", bp.vlr_depen, obrigatorio=True)
        for rend in info.rend_isento:
            ri_el = etree.SubElement(info_pgto_el, "rendIsento")
            add_texto(ri_el, "tpIsencao", rend.tp_isencao, obrigatorio=True)
            add_texto(ri_el, "vlrIsento", rend.vlr_isento, obrigatorio=True)
            add_texto(ri_el, "descRendimento", rend.desc_rendimento)
            add_texto(ri_el, "dtLaudo", rend.dt_laudo)
        for proc_ret in info.info_proc_ret:
            ipr = etree.SubElement(info_pgto_el, "infoProcRet")
            add_texto(ipr, "tpProcRet", proc_ret.tp_proc_ret, obrigatorio=True)
            add_texto(ipr, "nrProcRet", proc_ret.nr_proc_ret, obrigatorio=True)
            add_texto(ipr, "codSusp", proc_ret.cod_susp)
            add_texto(ipr, "vlrNRetido", proc_ret.vlr_n_retido)
            add_texto(ipr, "vlrDepJud", proc_ret.vlr_dep_jud)
            add_texto(ipr, "vlrCmpAnoCal", proc_ret.vlr_cmp_ano_cal)
            add_texto(ipr, "vlrCmpAnoAnt", proc_ret.vlr_cmp_ano_ant)
            add_texto(ipr, "vlrRendSusp", proc_ret.vlr_rend_susp)
            for ded in proc_ret.ded_susp:
                ds_el = etree.SubElement(ipr, "dedSusp")
                add_texto(ds_el, "indTpDeducao", ded.ind_tp_deducao, obrigatorio=True)
                add_texto(ds_el, "vlrDedSusp", ded.vlr_ded_susp)
                for bp in ded.benef_pen:
                    bp_el = etree.SubElement(ds_el, "benefPen")
                    add_texto(bp_el, "cpfDep", bp.cpf_dep, obrigatorio=True)
                    add_texto(bp_el, "vlrDepenSusp", bp.vlr_depen_susp, obrigatorio=True)
        if info.info_rra is not None:
            rra = etree.SubElement(info_pgto_el, "infoRRA")
            add_texto(rra, "tpProcRRA", info.info_rra.tp_proc_rra, obrigatorio=True)
            add_texto(rra, "nrProcRRA", info.info_rra.nr_proc_rra)
            add_texto(rra, "indOrigRec", info.info_rra.ind_orig_rec, obrigatorio=True)
            add_texto(rra, "descRRA", info.info_rra.desc_rra)
            add_texto(rra, "qtdMesesRRA", info.info_rra.qtd_meses_rra, obrigatorio=True)
            add_texto(rra, "cnpjOrigRecurso", info.info_rra.cnpj_orig_recurso)
            add_texto(rra, "cpfOrigRecurso", info.info_rra.cpf_orig_recurso)
            cls._montar_desp_proc_jud(rra, info.info_rra.desp_proc_jud)
        if info.info_proc_jud is not None:
            ipj = etree.SubElement(info_pgto_el, "infoProcJud")
            add_texto(ipj, "nrProc", info.info_proc_jud.nr_proc, obrigatorio=True)
            add_texto(ipj, "indOrigRec", info.info_proc_jud.ind_orig_rec, obrigatorio=True)
            add_texto(ipj, "cnpjOrigRecurso", info.info_proc_jud.cnpj_orig_recurso)
            add_texto(ipj, "cpfOrigRecurso", info.info_proc_jud.cpf_orig_recurso)
            add_texto(ipj, "desc", info.info_proc_jud.desc)
            cls._montar_desp_proc_jud(ipj, info.info_proc_jud.desp_proc_jud)
        if info.info_pgto_ext is not None:
            ext = etree.SubElement(info_pgto_el, "infoPgtoExt")
            add_texto(ext, "indNIF", info.info_pgto_ext.ind_nif, obrigatorio=True)
            add_texto(ext, "nifBenef", info.info_pgto_ext.nif_benef)
            add_texto(ext, "frmTribut", info.info_pgto_ext.frm_tribut, obrigatorio=True)
            if info.info_pgto_ext.end_ext is not None:
                end = etree.SubElement(ext, "endExt")
                ee = info.info_pgto_ext.end_ext
                add_texto(end, "dscLograd", ee.dsc_lograd)
                add_texto(end, "nrLograd", ee.nr_lograd)
                add_texto(end, "complem", ee.complem)
                add_texto(end, "bairro", ee.bairro)
                add_texto(end, "cidade", ee.cidade)
                add_texto(end, "estado", ee.estado)
                add_texto(end, "codPostal", ee.cod_postal)
                add_texto(end, "telef", ee.telef)

    @staticmethod
    def _montar_desp_proc_jud(pai: etree._Element, desp: DespProcJud | None) -> None:
        if desp is None:
            return
        dpj = etree.SubElement(pai, "despProcJud")
        add_texto(dpj, "vlrDespCustas", desp.vlr_desp_custas, obrigatorio=True)
        add_texto(dpj, "vlrDespAdvogados", desp.vlr_desp_advogados, obrigatorio=True)
        for adv in desp.ide_adv:
            ide_adv_el = etree.SubElement(dpj, "ideAdv")
            add_texto(ide_adv_el, "tpInscAdv", adv.tp_insc_adv, obrigatorio=True)
            add_texto(ide_adv_el, "nrInscAdv", adv.nr_insc_adv, obrigatorio=True)
            add_texto(ide_adv_el, "vlrAdv", adv.vlr_adv)

    @staticmethod
    def _montar_ide_op_saude(pai: etree._Element, op_saude: IdeOpSaude) -> None:
        os_el = etree.SubElement(pai, "ideOpSaude")
        add_texto(os_el, "nrInsc", op_saude.nr_insc, obrigatorio=True)
        add_texto(os_el, "regANS", op_saude.reg_ans)
        add_texto(os_el, "vlrSaude", op_saude.vlr_saude, obrigatorio=True)
        for reemb in op_saude.info_reemb:
            ir_el = etree.SubElement(os_el, "infoReemb")
            add_texto(ir_el, "tpInsc", reemb.tp_insc, obrigatorio=True)
            add_texto(ir_el, "nrInsc", reemb.nr_insc, obrigatorio=True)
            add_texto(ir_el, "vlrReemb", reemb.vlr_reemb)
            add_texto(ir_el, "vlrReembAnt", reemb.vlr_reemb_ant)
        for dep_pl in op_saude.info_depend_pl:
            idp_el = etree.SubElement(os_el, "infoDependPl")
            add_texto(idp_el, "cpfDep", dep_pl.cpf_dep, obrigatorio=True)
            add_texto(idp_el, "vlrSaude", dep_pl.vlr_saude, obrigatorio=True)
            for reemb_dep in dep_pl.info_reemb_dep:
                ird_el = etree.SubElement(idp_el, "infoReembDep")
                add_texto(ird_el, "tpInsc", reemb_dep.tp_insc, obrigatorio=True)
                add_texto(ird_el, "nrInsc", reemb_dep.nr_insc, obrigatorio=True)
                add_texto(ird_el, "vlrReemb", reemb_dep.vlr_reemb)
                add_texto(ird_el, "vlrReembAnt", reemb_dep.vlr_reemb_ant)

