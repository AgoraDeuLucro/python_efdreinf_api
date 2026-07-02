"""R-2020 - Servicos Prestados (Prestador de servicos com cessao de mao de obra ou
empreitada).

Fonte: R-2020-evtPrestadorServicos-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtServPrest" (o nome "evtPrestadorServicos"
e usado apenas como sufixo do namespace/nome de arquivo do XSD).

Observacao: o XSD deste evento define campos adicionais em "ideEvento" (indRetif,
nrRecibo, perApur) alem dos tres campos (tpAmb, procEmi, verProc) usados pelos eventos
"tabela". Esses campos ja sao suportados por ``py_reinf.envelope.IdeEvento`` (campos
opcionais `ind_retif`, `nr_recibo`, `per_apur`) -- basta preenche-los ao construir o
`IdeEvento` passado para este evento.
"""

from dataclasses import dataclass, field

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class InfoTpServ:
    """Informacoes sobre os tipos de servicos constantes da nota fiscal (1..9)."""

    tp_servico: int  # codigo de 9 digitos
    vlr_base_ret: str
    vlr_retencao: str
    vlr_ret_sub: str | None = None
    vlr_n_ret_princ: str | None = None
    vlr_servicos15: str | None = None
    vlr_servicos20: str | None = None
    vlr_servicos25: str | None = None
    vlr_adicional: str | None = None
    vlr_n_ret_adic: str | None = None


@dataclass
class Nfs:
    """Notas fiscais do prestador (minOccurs=1, maxOccurs=unbounded)."""

    serie: str
    num_docto: str
    dt_emissao_nf: str  # AAAA-MM-DD
    vlr_bruto: str
    obs: str | None = None
    info_tp_serv: list[InfoTpServ] = field(default_factory=list)  # minOccurs=1, maxOccurs=9


@dataclass
class InfoProcRetPr:
    """Informacoes de processo relativo a retencao principal (0..50)."""

    tp_proc_ret_princ: int  # 1 ou 2
    nr_proc_ret_princ: str
    valor_princ: str
    cod_susp_princ: str | None = None


@dataclass
class InfoProcRetAd:
    """Informacoes de processo relativo a retencao adicional (0..50)."""

    tp_proc_ret_adic: int  # 1 ou 2
    nr_proc_ret_adic: str
    valor_adic: str
    cod_susp_adic: str | None = None


@dataclass
class IdeTomador:
    """Identificacao dos tomadores dos servicos. Nao possui "indCPRB" (essa
    informacao existe apenas no R-2010)."""

    tp_insc_tomador: int  # 1 ou 4
    nr_insc_tomador: str
    ind_obra: int  # 0, 1 ou 2
    vlr_total_bruto: str
    vlr_total_base_ret: str
    vlr_total_ret_princ: str
    vlr_total_ret_adic: str | None = None
    vlr_total_n_ret_princ: str | None = None
    vlr_total_n_ret_adic: str | None = None
    nfs: list[Nfs] = field(default_factory=list)  # minOccurs=1, maxOccurs=unbounded
    info_proc_ret_pr: list[InfoProcRetPr] = field(default_factory=list)
    info_proc_ret_ad: list[InfoProcRetAd] = field(default_factory=list)


@dataclass
class IdeEstabPrest:
    """Registro que identifica o estabelecimento "prestador" dos servicos."""

    tp_insc_estab_prest: int  # 1
    nr_insc_estab_prest: str
    ide_tomador: IdeTomador


@registrar("R-2020")
@dataclass
class EventoR2020(EventoBase):
    codigo = "R-2020"
    nome_evento = "evtPrestadorServicos"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtServPrest"
    tag_info = "infoServPrest"
    categoria = EventoCategoria.PERIODICO

    # minOccurs="1" no XSD; default None apenas por restricao de ordenacao dos
    # campos do dataclass (EventoBase.id_evento ja possui valor default).
    ide_estab_prest: IdeEstabPrest | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if not self.ide_estab_prest:
            return
        ideb = self.ide_estab_prest
        iep = etree.SubElement(elemento_info, "ideEstabPrest")
        add_texto(iep, "tpInscEstabPrest", ideb.tp_insc_estab_prest, obrigatorio=True)
        add_texto(iep, "nrInscEstabPrest", ideb.nr_insc_estab_prest, obrigatorio=True)
        self._montar_ide_tomador(iep, ideb.ide_tomador)

    @staticmethod
    def _montar_ide_tomador(pai: etree._Element, ide: IdeTomador) -> None:
        it = etree.SubElement(pai, "ideTomador")
        add_texto(it, "tpInscTomador", ide.tp_insc_tomador, obrigatorio=True)
        add_texto(it, "nrInscTomador", ide.nr_insc_tomador, obrigatorio=True)
        add_texto(it, "indObra", ide.ind_obra, obrigatorio=True)
        add_texto(it, "vlrTotalBruto", ide.vlr_total_bruto, obrigatorio=True)
        add_texto(it, "vlrTotalBaseRet", ide.vlr_total_base_ret, obrigatorio=True)
        add_texto(it, "vlrTotalRetPrinc", ide.vlr_total_ret_princ, obrigatorio=True)
        add_texto(it, "vlrTotalRetAdic", ide.vlr_total_ret_adic)
        add_texto(it, "vlrTotalNRetPrinc", ide.vlr_total_n_ret_princ)
        add_texto(it, "vlrTotalNRetAdic", ide.vlr_total_n_ret_adic)
        for nf in ide.nfs:
            nf_elem = etree.SubElement(it, "nfs")
            add_texto(nf_elem, "serie", nf.serie, obrigatorio=True)
            add_texto(nf_elem, "numDocto", nf.num_docto, obrigatorio=True)
            add_texto(nf_elem, "dtEmissaoNF", nf.dt_emissao_nf, obrigatorio=True)
            add_texto(nf_elem, "vlrBruto", nf.vlr_bruto, obrigatorio=True)
            add_texto(nf_elem, "obs", nf.obs)
            for its in nf.info_tp_serv:
                its_elem = etree.SubElement(nf_elem, "infoTpServ")
                add_texto(its_elem, "tpServico", its.tp_servico, obrigatorio=True)
                add_texto(its_elem, "vlrBaseRet", its.vlr_base_ret, obrigatorio=True)
                add_texto(its_elem, "vlrRetencao", its.vlr_retencao, obrigatorio=True)
                add_texto(its_elem, "vlrRetSub", its.vlr_ret_sub)
                add_texto(its_elem, "vlrNRetPrinc", its.vlr_n_ret_princ)
                add_texto(its_elem, "vlrServicos15", its.vlr_servicos15)
                add_texto(its_elem, "vlrServicos20", its.vlr_servicos20)
                add_texto(its_elem, "vlrServicos25", its.vlr_servicos25)
                add_texto(its_elem, "vlrAdicional", its.vlr_adicional)
                add_texto(its_elem, "vlrNRetAdic", its.vlr_n_ret_adic)
        for proc in ide.info_proc_ret_pr:
            proc_elem = etree.SubElement(it, "infoProcRetPr")
            add_texto(proc_elem, "tpProcRetPrinc", proc.tp_proc_ret_princ, obrigatorio=True)
            add_texto(proc_elem, "nrProcRetPrinc", proc.nr_proc_ret_princ, obrigatorio=True)
            add_texto(proc_elem, "codSuspPrinc", proc.cod_susp_princ)
            add_texto(proc_elem, "valorPrinc", proc.valor_princ, obrigatorio=True)
        for proc in ide.info_proc_ret_ad:
            proc_elem = etree.SubElement(it, "infoProcRetAd")
            add_texto(proc_elem, "tpProcRetAdic", proc.tp_proc_ret_adic, obrigatorio=True)
            add_texto(proc_elem, "nrProcRetAdic", proc.nr_proc_ret_adic, obrigatorio=True)
            add_texto(proc_elem, "codSuspAdic", proc.cod_susp_adic)
            add_texto(proc_elem, "valorAdic", proc.valor_adic, obrigatorio=True)
