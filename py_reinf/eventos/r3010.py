"""R-3010 - Espetaculo Desportivo.

Fonte: R-3010-evtEspDesportivo-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtEspDesportivo".

Estrutura oficial do XSD (evtEspDesportivo):
    ideEvento (indRetif, nrRecibo?, dtApuracao, tpAmb, procEmi, verProc)
    ideContri (tpInsc, nrInsc,
               ideEstab (tpInscEstab, nrInscEstab,
                         boletim[1..unbounded] (nrBoletim, tpCompeticao, categEvento,
                                                 modDesportiva, nomeCompeticao,
                                                 cnpjMandante, cnpjVisitante?,
                                                 nomeVisitante?, pracaDesportiva,
                                                 codMunic?, uf, qtdePagantes,
                                                 qtdeNaoPagantes,
                                                 receitaIngressos[1..999] (tpIngresso,
                                                     descIngr, qtdeIngrVenda,
                                                     qtdeIngrVendidos, qtdeIngrDev,
                                                     precoIndiv, vlrTotal),
                                                 outrasReceitas[0..999] (tpReceita,
                                                     vlrReceita, descReceita)),
                         receitaTotal[1..1] (vlrReceitaTotal, vlrCP, vlrCPSuspTotal?,
                                             vlrReceitaClubes, vlrRetParc,
                                             infoProc[0..50] (tpProc, nrProc,
                                                 codSusp?, vlrCPSusp))))

Observacao importante: assim como R-2098, o XSD oficial deste evento NAO possui
nenhum elemento de conteudo ("info...") - todo o dado especifico fica DENTRO de
ideEvento (indRetif/nrRecibo/dtApuracao) e DENTRO de ideContri (ideEstab, com os
boletins e a totalizacao de receita). Note tambem que "receitaTotal" e IRMAO de
"boletim" dentro de "ideEstab" (uma totalizacao unica para o estabelecimento, nao
uma totalizacao por boletim).

Os campos de ideEvento (indRetif, nrRecibo, dtApuracao) ja sao suportados
nativamente por ``py_reinf.envelope.IdeEvento`` (campos `ind_retif`, `nr_recibo`,
`dt_apuracao`) -- basta preenche-los ao construir o `IdeEvento` passado para este
evento. O bloco "ideEstab" (dentro de ideContri) e montado via o hook
`montar_conteudo_ide_contri` de `EventoBase` (`tag_info = None`, pois nao ha
elemento de conteudo separado).
"""

from dataclasses import dataclass, field

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class ReceitaIngresso:
    tp_ingresso: int
    desc_ingr: str
    qtde_ingr_venda: int
    qtde_ingr_vendidos: int
    qtde_ingr_dev: int
    preco_indiv: str
    vlr_total: str


@dataclass
class OutraReceita:
    tp_receita: int
    vlr_receita: str
    desc_receita: str


@dataclass
class Boletim:
    nr_boletim: str
    tp_competicao: int
    categ_evento: int
    mod_desportiva: str
    nome_competicao: str
    cnpj_mandante: str
    praca_desportiva: str
    uf: str
    qtde_pagantes: int
    qtde_nao_pagantes: int
    cnpj_visitante: str | None = None
    nome_visitante: str | None = None
    cod_munic: int | None = None
    receita_ingressos: list[ReceitaIngresso] = field(default_factory=list)
    outras_receitas: list[OutraReceita] = field(default_factory=list)


@dataclass
class InfoProc:
    tp_proc: int
    nr_proc: str
    vlr_cp_susp: str
    cod_susp: str | None = None


@dataclass
class ReceitaTotal:
    vlr_receita_total: str
    vlr_cp: str
    vlr_receita_clubes: str
    vlr_ret_parc: str
    vlr_cp_susp_total: str | None = None
    info_proc: list[InfoProc] = field(default_factory=list)


@dataclass
class IdeEstab:
    tp_insc_estab: int
    nr_insc_estab: str
    receita_total: ReceitaTotal
    boletim: list[Boletim] = field(default_factory=list)


@registrar("R-3010")
@dataclass
class EventoR3010(EventoBase):
    codigo = "R-3010"
    nome_evento = "evtEspDesportivo"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtEspDesportivo"
    tag_info = None
    categoria = EventoCategoria.PERIODICO

    # Campo de ideContri (ideEstab), obrigatorio no XSD.
    ide_estab: IdeEstab | None = None

    def montar_conteudo_ide_contri(self, elemento_ide_contri: etree._Element) -> None:
        if not self.ide_estab:
            return
        estab = etree.SubElement(elemento_ide_contri, "ideEstab")
        add_texto(estab, "tpInscEstab", self.ide_estab.tp_insc_estab, obrigatorio=True)
        add_texto(estab, "nrInscEstab", self.ide_estab.nr_insc_estab, obrigatorio=True)
        for bol in self.ide_estab.boletim:
            self._montar_boletim(estab, bol)
        self._montar_receita_total(estab, self.ide_estab.receita_total)

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        # Nao ha elemento de conteudo separado para este evento (ver docstring do
        # modulo); todo o conteudo e montado em ideEvento (via IdeEvento) e ideContri
        # (via montar_conteudo_ide_contri).
        return None

    @staticmethod
    def _montar_boletim(pai: etree._Element, bol: Boletim) -> None:
        b = etree.SubElement(pai, "boletim")
        add_texto(b, "nrBoletim", bol.nr_boletim, obrigatorio=True)
        add_texto(b, "tpCompeticao", bol.tp_competicao, obrigatorio=True)
        add_texto(b, "categEvento", bol.categ_evento, obrigatorio=True)
        add_texto(b, "modDesportiva", bol.mod_desportiva, obrigatorio=True)
        add_texto(b, "nomeCompeticao", bol.nome_competicao, obrigatorio=True)
        add_texto(b, "cnpjMandante", bol.cnpj_mandante, obrigatorio=True)
        add_texto(b, "cnpjVisitante", bol.cnpj_visitante)
        add_texto(b, "nomeVisitante", bol.nome_visitante)
        add_texto(b, "pracaDesportiva", bol.praca_desportiva, obrigatorio=True)
        add_texto(b, "codMunic", bol.cod_munic)
        add_texto(b, "uf", bol.uf, obrigatorio=True)
        add_texto(b, "qtdePagantes", bol.qtde_pagantes, obrigatorio=True)
        add_texto(b, "qtdeNaoPagantes", bol.qtde_nao_pagantes, obrigatorio=True)
        for ri in bol.receita_ingressos:
            r = etree.SubElement(b, "receitaIngressos")
            add_texto(r, "tpIngresso", ri.tp_ingresso, obrigatorio=True)
            add_texto(r, "descIngr", ri.desc_ingr, obrigatorio=True)
            add_texto(r, "qtdeIngrVenda", ri.qtde_ingr_venda, obrigatorio=True)
            add_texto(r, "qtdeIngrVendidos", ri.qtde_ingr_vendidos, obrigatorio=True)
            add_texto(r, "qtdeIngrDev", ri.qtde_ingr_dev, obrigatorio=True)
            add_texto(r, "precoIndiv", ri.preco_indiv, obrigatorio=True)
            add_texto(r, "vlrTotal", ri.vlr_total, obrigatorio=True)
        for outra in bol.outras_receitas:
            o = etree.SubElement(b, "outrasReceitas")
            add_texto(o, "tpReceita", outra.tp_receita, obrigatorio=True)
            add_texto(o, "vlrReceita", outra.vlr_receita, obrigatorio=True)
            add_texto(o, "descReceita", outra.desc_receita, obrigatorio=True)

    @staticmethod
    def _montar_receita_total(pai: etree._Element, rt: ReceitaTotal) -> None:
        elem = etree.SubElement(pai, "receitaTotal")
        add_texto(elem, "vlrReceitaTotal", rt.vlr_receita_total, obrigatorio=True)
        add_texto(elem, "vlrCP", rt.vlr_cp, obrigatorio=True)
        add_texto(elem, "vlrCPSuspTotal", rt.vlr_cp_susp_total)
        add_texto(elem, "vlrReceitaClubes", rt.vlr_receita_clubes, obrigatorio=True)
        add_texto(elem, "vlrRetParc", rt.vlr_ret_parc, obrigatorio=True)
        for ip in rt.info_proc:
            p = etree.SubElement(elem, "infoProc")
            add_texto(p, "tpProc", ip.tp_proc, obrigatorio=True)
            add_texto(p, "nrProc", ip.nr_proc, obrigatorio=True)
            add_texto(p, "codSusp", ip.cod_susp)
            add_texto(p, "vlrCPSusp", ip.vlr_cp_susp, obrigatorio=True)
