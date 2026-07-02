"""R-2030 - Recursos Recebidos por Associacao Desportiva.

Fonte: R-2030-evtRecursoRecebidoAssociacao-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 -
CNPJ Alfanumerico). A tag raiz real do evento e "evtAssocDespRec".

Observacao de modelagem: no XSD oficial, o bloco "ideEstab" (com "tpInscEstab",
"nrInscEstab" e a lista "recursosRec") fica aninhado DENTRO de "ideContri", e nao ha
nenhum elemento "info*" separado apos "ideContri" -- por isso `tag_info = None` e o
conteudo e montado via `montar_conteudo_ide_contri` (hook de `EventoBase`), que insere
"ideEstab" como filho de "ideContri", fielmente ao XSD. O evento nao possui o padrao de
escolha inclusao/alteracao/exclusao: e um evento "flat" cujo unico grupo repetivel de
primeiro nivel e "recursosRec" (que por sua vez contem a lista "infoRecurso", tambem
obrigatoria e "unbounded").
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
class RecursosRec:
    vlr_total_rec: str
    vlr_total_ret: str
    cnpj_orig_recurso: str | None = None
    rec_empr_ext: str | None = None  # "S"
    nm_empr_ext: str | None = None
    vlr_total_n_ret: str | None = None
    info_recurso: list[InfoRecurso] = field(default_factory=list)  # obrigatorio: >= 1 item
    info_proc: list[InfoProc] = field(default_factory=list)  # 0..50


@dataclass
class IdeEstab:
    tp_insc_estab: int  # 1
    nr_insc_estab: str
    recursos_rec: list[RecursosRec] = field(default_factory=list)  # obrigatorio: >= 1 item


@registrar("R-2030")
@dataclass
class EventoR2030(EventoBase):
    codigo = "R-2030"
    nome_evento = "evtRecursoRecebidoAssociacao"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtAssocDespRec"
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
        for rec in ide.recursos_rec:
            rec_elem = etree.SubElement(ie, "recursosRec")
            add_texto(rec_elem, "cnpjOrigRecurso", rec.cnpj_orig_recurso)
            add_texto(rec_elem, "recEmprExt", rec.rec_empr_ext)
            add_texto(rec_elem, "nmEmprExt", rec.nm_empr_ext)
            add_texto(rec_elem, "vlrTotalRec", rec.vlr_total_rec, obrigatorio=True)
            add_texto(rec_elem, "vlrTotalRet", rec.vlr_total_ret, obrigatorio=True)
            add_texto(rec_elem, "vlrTotalNRet", rec.vlr_total_n_ret)
            for ir in rec.info_recurso:
                ir_elem = etree.SubElement(rec_elem, "infoRecurso")
                add_texto(ir_elem, "tpRepasse", ir.tp_repasse, obrigatorio=True)
                add_texto(ir_elem, "descRecurso", ir.desc_recurso, obrigatorio=True)
                add_texto(ir_elem, "vlrBruto", ir.vlr_bruto, obrigatorio=True)
                add_texto(ir_elem, "vlrRetApur", ir.vlr_ret_apur, obrigatorio=True)
            for ip in rec.info_proc:
                ip_elem = etree.SubElement(rec_elem, "infoProc")
                add_texto(ip_elem, "tpProc", ip.tp_proc, obrigatorio=True)
                add_texto(ip_elem, "nrProc", ip.nr_proc, obrigatorio=True)
                add_texto(ip_elem, "codSusp", ip.cod_susp)
                add_texto(ip_elem, "vlrNRet", ip.vlr_n_ret, obrigatorio=True)

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        # Nao ha elemento "info{Nome}" separado neste evento (ver docstring do modulo).
        return None
