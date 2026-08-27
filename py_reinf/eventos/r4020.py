"""R-4020 - Pagamentos/Creditos a Beneficiario Pessoa Juridica.

Fonte: R-4020-evt4020PagtoBeneficiarioPJ-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtRetPJ" (o nome "evt4020PagtoBeneficiarioPJ" e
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

from ..xml_utils import add_texto, formatar_valor_reinf
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class InfoComplContri:
    nat_jur: int


@dataclass
class Retencoes:
    """Retencoes na fonte dentro de ``infoPgto/retencoes`` (XSD R-4020).

    Valores monetarios devem seguir o padrao ``N,DD`` (virgula decimal), ou podem
    ser ``int``/``float``/``Decimal`` — a serializacao normaliza via
    ``formatar_valor_reinf``.
    """

    vlr_base_ir: str | None = None
    vlr_ir: str | None = None
    vlr_base_agreg: str | None = None
    vlr_agreg: str | None = None
    vlr_base_csll: str | None = None
    vlr_csll: str | None = None
    vlr_base_cofins: str | None = None
    vlr_cofins: str | None = None
    vlr_base_pp: str | None = None
    vlr_pp: str | None = None


@dataclass
class InfoProcRet:
    tp_proc_ret: int  # 1|2
    nr_proc_ret: str
    cod_susp: str | None = None
    vlr_base_susp_ir: str | None = None
    vlr_nir: str | None = None
    vlr_dep_ir: str | None = None
    vlr_base_susp_csll: str | None = None
    vlr_ncsll: str | None = None
    vlr_dep_csll: str | None = None
    vlr_base_susp_cofins: str | None = None
    vlr_n_cofins: str | None = None
    vlr_dep_cofins: str | None = None
    vlr_base_susp_pp: str | None = None
    vlr_npp: str | None = None
    vlr_dep_pp: str | None = None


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
    rel_font_pg: int
    frm_tribut: str
    nif_benef: str | None = None
    end_ext: EndExt | None = None


@dataclass
class InfoPgto:
    """Pagamento em ``idePgto/infoPgto`` (XSD R-4020).

    Tags de valor: ``vlrBruto`` e o bloco plano ``retencoes`` (nao existe
    ``vlrRendBruto``/``infoIR``/``infoAgRet`` neste evento). Monetarios usam
    padrao ``N,DD`` ou sao normalizados na serializacao por ``formatar_valor_reinf``.
    """

    dt_fg: str
    vlr_bruto: str | None = None
    ind_fci_scp: int | None = None
    nr_insc_fci_scp: str | None = None
    perc_scp: str | None = None
    ind_jud: str | None = None
    pais_resid_ext: str | None = None
    dt_escr_cont: str | None = None
    observ: str | None = None
    retencoes: Retencoes | None = None
    info_proc_ret: list[InfoProcRet] = field(default_factory=list)
    info_proc_jud: InfoProcJud | None = None
    info_pgto_ext: InfoPgtoExt | None = None


@dataclass
class IdePgto:
    nat_rend: str
    observ: str | None = None
    info_pgto: list[InfoPgto] = field(default_factory=list)


@dataclass
class IdeBenef:
    cnpj_benef: str | None = None
    nm_benef: str | None = None
    isen_imun: int | None = None  # 2|3
    ide_evt_adic: str | None = None
    ide_pgto: list[IdePgto] = field(default_factory=list)


@dataclass
class IdeEstab:
    tp_insc_estab: int  # 1|2|3
    nr_insc_estab: str
    ide_benef: IdeBenef


@registrar("R-4020")
@dataclass
class EventoR4020(EventoBase):
    codigo = "R-4020"
    nome_evento = "evt4020PagtoBeneficiarioPJ"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtRetPJ"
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
        add_texto(ide_benef_el, "cnpjBenef", benef.cnpj_benef)
        add_texto(ide_benef_el, "nmBenef", benef.nm_benef)
        add_texto(ide_benef_el, "isenImun", benef.isen_imun)
        add_texto(ide_benef_el, "ideEvtAdic", benef.ide_evt_adic)
        for pgto in benef.ide_pgto:
            ide_pgto_el = etree.SubElement(ide_benef_el, "idePgto")
            add_texto(ide_pgto_el, "natRend", pgto.nat_rend, obrigatorio=True)
            add_texto(ide_pgto_el, "observ", pgto.observ)
            for info in pgto.info_pgto:
                cls._montar_info_pgto(ide_pgto_el, info)

    @classmethod
    def _montar_info_pgto(cls, pai: etree._Element, info: InfoPgto) -> None:
        info_pgto_el = etree.SubElement(pai, "infoPgto")
        add_texto(info_pgto_el, "dtFG", info.dt_fg, obrigatorio=True)
        add_texto(info_pgto_el, "vlrBruto", formatar_valor_reinf(info.vlr_bruto))
        add_texto(info_pgto_el, "indFciScp", info.ind_fci_scp)
        add_texto(info_pgto_el, "nrInscFciScp", info.nr_insc_fci_scp)
        add_texto(info_pgto_el, "percSCP", info.perc_scp)
        add_texto(info_pgto_el, "indJud", info.ind_jud)
        add_texto(info_pgto_el, "paisResidExt", info.pais_resid_ext)
        add_texto(info_pgto_el, "dtEscrCont", info.dt_escr_cont)
        add_texto(info_pgto_el, "observ", info.observ)
        if info.retencoes is not None:
            ret = etree.SubElement(info_pgto_el, "retencoes")
            add_texto(ret, "vlrBaseIR", formatar_valor_reinf(info.retencoes.vlr_base_ir))
            add_texto(ret, "vlrIR", formatar_valor_reinf(info.retencoes.vlr_ir))
            add_texto(ret, "vlrBaseAgreg", formatar_valor_reinf(info.retencoes.vlr_base_agreg))
            add_texto(ret, "vlrAgreg", formatar_valor_reinf(info.retencoes.vlr_agreg))
            add_texto(ret, "vlrBaseCSLL", formatar_valor_reinf(info.retencoes.vlr_base_csll))
            add_texto(ret, "vlrCSLL", formatar_valor_reinf(info.retencoes.vlr_csll))
            add_texto(ret, "vlrBaseCofins", formatar_valor_reinf(info.retencoes.vlr_base_cofins))
            add_texto(ret, "vlrCofins", formatar_valor_reinf(info.retencoes.vlr_cofins))
            add_texto(ret, "vlrBasePP", formatar_valor_reinf(info.retencoes.vlr_base_pp))
            add_texto(ret, "vlrPP", formatar_valor_reinf(info.retencoes.vlr_pp))
        for proc_ret in info.info_proc_ret:
            ipr = etree.SubElement(info_pgto_el, "infoProcRet")
            add_texto(ipr, "tpProcRet", proc_ret.tp_proc_ret, obrigatorio=True)
            add_texto(ipr, "nrProcRet", proc_ret.nr_proc_ret, obrigatorio=True)
            add_texto(ipr, "codSusp", proc_ret.cod_susp)
            add_texto(ipr, "vlrBaseSuspIR", formatar_valor_reinf(proc_ret.vlr_base_susp_ir))
            add_texto(ipr, "vlrNIR", formatar_valor_reinf(proc_ret.vlr_nir))
            add_texto(ipr, "vlrDepIR", formatar_valor_reinf(proc_ret.vlr_dep_ir))
            add_texto(ipr, "vlrBaseSuspCSLL", formatar_valor_reinf(proc_ret.vlr_base_susp_csll))
            add_texto(ipr, "vlrNCSLL", formatar_valor_reinf(proc_ret.vlr_ncsll))
            add_texto(ipr, "vlrDepCSLL", formatar_valor_reinf(proc_ret.vlr_dep_csll))
            add_texto(ipr, "vlrBaseSuspCofins", formatar_valor_reinf(proc_ret.vlr_base_susp_cofins))
            add_texto(ipr, "vlrNCofins", formatar_valor_reinf(proc_ret.vlr_n_cofins))
            add_texto(ipr, "vlrDepCofins", formatar_valor_reinf(proc_ret.vlr_dep_cofins))
            add_texto(ipr, "vlrBaseSuspPP", formatar_valor_reinf(proc_ret.vlr_base_susp_pp))
            add_texto(ipr, "vlrNPP", formatar_valor_reinf(proc_ret.vlr_npp))
            add_texto(ipr, "vlrDepPP", formatar_valor_reinf(proc_ret.vlr_dep_pp))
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
            add_texto(ext, "relFontPg", info.info_pgto_ext.rel_font_pg, obrigatorio=True)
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
        add_texto(dpj, "vlrDespCustas", formatar_valor_reinf(desp.vlr_desp_custas), obrigatorio=True)
        add_texto(
            dpj, "vlrDespAdvogados", formatar_valor_reinf(desp.vlr_desp_advogados), obrigatorio=True
        )
        for adv in desp.ide_adv:
            ide_adv_el = etree.SubElement(dpj, "ideAdv")
            add_texto(ide_adv_el, "tpInscAdv", adv.tp_insc_adv, obrigatorio=True)
            add_texto(ide_adv_el, "nrInscAdv", adv.nr_insc_adv, obrigatorio=True)
            add_texto(ide_adv_el, "vlrAdv", formatar_valor_reinf(adv.vlr_adv))

