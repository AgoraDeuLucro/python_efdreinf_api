"""S-1210 - Pagamentos de Rendimentos do Trabalho.

Fonte: leiaute S-1.3. Tag: evtPgtos.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote


@dataclass
class InfoPgto:
    dt_pgto: str
    tp_pgto: int
    per_ref: str | None = None
    ide_dm_dev: str | None = None
    vr_liq: str | None = None


@registrar("S-1210")
@dataclass
class EventoS1210(EventoBase):
    """Evento S-1210 — pagamentos."""

    codigo = "S-1210"
    nome_evento = "evtPgtos"
    tag_evento = "evtPgtos"
    tag_info = None
    categoria = EventoCategoria.PERIODICO
    grupo_lote = int(GrupoLote.PERIODICOS)

    cpf_benef: str | None = None
    info_pgtos: list[InfoPgto] = field(default_factory=list)

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta ideBenef e infoPgto do S-1210.

        Args:
            elemento_info: Elemento ``evtPgtos``.

        Documentação:
            Leiaute S-1210 S-1.3.
        """
        ide = etree.SubElement(elemento_info, "ideBenef")
        add_texto(ide, "cpfBenef", self.cpf_benef, obrigatorio=True)
        for pg in self.info_pgtos:
            info = etree.SubElement(elemento_info, "infoPgto")
            add_texto(info, "dtPgto", pg.dt_pgto, obrigatorio=True)
            add_texto(info, "tpPgto", pg.tp_pgto, obrigatorio=True)
            add_texto(info, "perRef", pg.per_ref)
            add_texto(info, "ideDmDev", pg.ide_dm_dev)
            add_texto(info, "vrLiq", pg.vr_liq)
