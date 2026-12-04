"""S-3000 - Exclusao de Eventos.

Fonte: leiaute S-1.3. Tag: evtExclusao.
O grupo do lote deve ser o do evento excluido (tabela / nao periodico / periodico).
"""

from __future__ import annotations

from dataclasses import dataclass

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote


# Mapa simplificado codigo -> grupo de lote do evento original
_GRUPO_POR_EVENTO = {
    "S-1000": GrupoLote.TABELAS,
    "S-1005": GrupoLote.TABELAS,
    "S-1010": GrupoLote.TABELAS,
    "S-1070": GrupoLote.TABELAS,
    "S-2200": GrupoLote.NAO_PERIODICOS,
    "S-2206": GrupoLote.NAO_PERIODICOS,
    "S-2299": GrupoLote.NAO_PERIODICOS,
    "S-2300": GrupoLote.NAO_PERIODICOS,
    "S-2399": GrupoLote.NAO_PERIODICOS,
    "S-1200": GrupoLote.PERIODICOS,
    "S-1210": GrupoLote.PERIODICOS,
    "S-1299": GrupoLote.PERIODICOS,
}


@dataclass
class InfoExclusao:
    tp_evento: str  # ex.: S-1200
    nr_rec_evt: str
    ind_retif: int | None = None


@registrar("S-3000")
@dataclass
class EventoS3000(EventoBase):
    """Evento S-3000 — exclusao de eventos."""

    codigo = "S-3000"
    nome_evento = "evtExclusao"
    tag_evento = "evtExclusao"
    tag_info = "infoExclusao"
    categoria = EventoCategoria.EXCLUSAO

    info_exclusao: InfoExclusao | None = None

    @property
    def grupo_lote(self) -> int:  # type: ignore[override]
        """Grupo do lote conforme o evento excluido.

        Returns:
            1, 2 ou 3 conforme ``tp_evento``.

        Documentação:
            Manual eSocial v1.16 §7.5 — S-3000 segue o grupo do evento original.
        """
        if self.info_exclusao and self.info_exclusao.tp_evento in _GRUPO_POR_EVENTO:
            return int(_GRUPO_POR_EVENTO[self.info_exclusao.tp_evento])
        return int(GrupoLote.NAO_PERIODICOS)

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta infoExclusao do S-3000.

        Args:
            elemento_info: Elemento ``infoExclusao``.

        Documentação:
            Leiaute S-3000 S-1.3.
        """
        if self.info_exclusao is None:
            return
        add_texto(elemento_info, "tpEvento", self.info_exclusao.tp_evento, obrigatorio=True)
        add_texto(elemento_info, "nrRecEvt", self.info_exclusao.nr_rec_evt, obrigatorio=True)
        add_texto(elemento_info, "indRetif", self.info_exclusao.ind_retif)
