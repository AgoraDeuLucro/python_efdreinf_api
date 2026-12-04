"""S-1200 - Remuneracao de Trabalhador vinculado ao Regime Geral de Previdencia Social.

Fonte: leiaute S-1.3. Tag: evtRemun.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote


@dataclass
class ItensRemun:
    cod_rubr: str
    ide_tab_rubr: str
    vr_rubr: str
    ind_apur_ir: int | None = None
    qtd_rubr: str | None = None
    fator_rubr: str | None = None


@dataclass
class DmDev:
    ide_dm_dev: str
    cod_categ: int
    itens_remun: list[ItensRemun] = field(default_factory=list)


@registrar("S-1200")
@dataclass
class EventoS1200(EventoBase):
    """Evento S-1200 — remuneracao RGPS."""

    codigo = "S-1200"
    nome_evento = "evtRemun"
    tag_evento = "evtRemun"
    tag_info = None
    categoria = EventoCategoria.PERIODICO
    grupo_lote = int(GrupoLote.PERIODICOS)

    cpf_trab: str | None = None
    dm_devs: list[DmDev] = field(default_factory=list)

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta ideTrabalhador e dmDev do S-1200.

        Args:
            elemento_info: Elemento ``evtRemun``.

        Documentação:
            Leiaute S-1200 S-1.3.
        """
        ide = etree.SubElement(elemento_info, "ideTrabalhador")
        add_texto(ide, "cpfTrab", self.cpf_trab, obrigatorio=True)
        for dm in self.dm_devs:
            dm_el = etree.SubElement(elemento_info, "dmDev")
            add_texto(dm_el, "ideDmDev", dm.ide_dm_dev, obrigatorio=True)
            add_texto(dm_el, "codCateg", dm.cod_categ, obrigatorio=True)
            info = etree.SubElement(dm_el, "infoPerApur")
            ide_estab = etree.SubElement(info, "ideEstabLot")
            # estrutura minima: itensRemun sob ideEstabLot simplificado
            for item in dm.itens_remun:
                rem = etree.SubElement(ide_estab, "remunPerApur")
                it = etree.SubElement(rem, "itensRemun")
                add_texto(it, "codRubr", item.cod_rubr, obrigatorio=True)
                add_texto(it, "ideTabRubr", item.ide_tab_rubr, obrigatorio=True)
                add_texto(it, "vrRubr", item.vr_rubr, obrigatorio=True)
                add_texto(it, "indApurIR", item.ind_apur_ir)
                add_texto(it, "qtdRubr", item.qtd_rubr)
                add_texto(it, "fatorRubr", item.fator_rubr)
