"""R-2040 - Recursos Repassados para Associacao Desportiva.

Fonte: R-2040-evtRecursoRepassadoAssociacao-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 -
CNPJ Alfanumerico). A tag raiz real do evento e "evtAssocDespRep".

Observacao de modelagem: assim como no R-2030, o bloco "ideEstab" (com "tpInscEstab",
"nrInscEstab" e a lista "recursosRep") fica aninhado DENTRO de "ideContri" no XSD
oficial, e nao ha nenhum elemento "info*" separado apos "ideContri" -- por isso
`tag_info = None` e o conteudo e montado via `montar_conteudo_ide_contri` (hook de
`EventoBase`), que insere "ideEstab" como filho de "ideContri", fielmente ao XSD. O
evento nao possui o padrao de escolha inclusao/alteracao/exclusao: e um evento "flat"
cujo unico grupo repetivel de primeiro nivel e "recursosRep" (que por sua vez contem a
lista "infoRecurso", tambem obrigatoria e "unbounded").
"""

from dataclasses import dataclass, field

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class InfoRecurso:
    tp_repasse: int  # 1 a 5
    desc_recurso: str
    vlr_bruto: str
    vlr_ret_apur: str


@dataclass
class InfoProc:
    tp_proc: int  # 1 ou 2
    nr_proc: str
    vlr_n_ret: str
    cod_susp: str | None = None


@dataclass
class RecursosRep:
    cnpj_assoc_desp: str
    vlr_total_rep: str
    vlr_total_ret: str
    vlr_total_n_ret: str | None = None
    info_recurso: list[InfoRecurso] = field(default_factory=list)  # obrigatorio: >= 1 item
    info_proc: list[InfoProc] = field(default_factory=list)  # 0..50


@dataclass
class IdeEstab:
    tp_insc_estab: int  # 1
    nr_insc_estab: str
    recursos_rep: list[RecursosRep] = field(default_factory=list)  # obrigatorio: >= 1 item


@registrar("R-2040")
@dataclass
class EventoR2040(EventoBase):
    codigo = "R-2040"
    nome_evento = "evtRecursoRepassadoAssociacao"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtAssocDespRep"
    tag_info = None
    categoria = EventoCategoria.PERIODICO

    ide_estab: IdeEstab | None = None

    def montar_conteudo_ide_contri(self, elemento_ide_contri: etree._Element) -> None:
        if not self.ide_estab:
            return
        ide = self.ide_estab
        ie = etree.SubElement(elemento_ide_contri, "ideEstab")
        add_texto(ie, "tpInscEstab", ide.tp_insc_estab, obrigatorio=True)
        add_texto(ie, "nrInscEstab", ide.nr_insc_estab, obrigatorio=True)
        for rep in ide.recursos_rep:
            rep_elem = etree.SubElement(ie, "recursosRep")
            add_texto(rep_elem, "cnpjAssocDesp", rep.cnpj_assoc_desp, obrigatorio=True)
            add_texto(rep_elem, "vlrTotalRep", rep.vlr_total_rep, obrigatorio=True)
            add_texto(rep_elem, "vlrTotalRet", rep.vlr_total_ret, obrigatorio=True)
            add_texto(rep_elem, "vlrTotalNRet", rep.vlr_total_n_ret)
            for ir in rep.info_recurso:
                ir_elem = etree.SubElement(rep_elem, "infoRecurso")
                add_texto(ir_elem, "tpRepasse", ir.tp_repasse, obrigatorio=True)
                add_texto(ir_elem, "descRecurso", ir.desc_recurso, obrigatorio=True)
                add_texto(ir_elem, "vlrBruto", ir.vlr_bruto, obrigatorio=True)
                add_texto(ir_elem, "vlrRetApur", ir.vlr_ret_apur, obrigatorio=True)
            for ip in rep.info_proc:
                ip_elem = etree.SubElement(rep_elem, "infoProc")
                add_texto(ip_elem, "tpProc", ip.tp_proc, obrigatorio=True)
                add_texto(ip_elem, "nrProc", ip.nr_proc, obrigatorio=True)
                add_texto(ip_elem, "codSusp", ip.cod_susp)
                add_texto(ip_elem, "vlrNRet", ip.vlr_n_ret, obrigatorio=True)

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        # Nao ha elemento "info{Nome}" separado neste evento (ver docstring do modulo).
        return None
