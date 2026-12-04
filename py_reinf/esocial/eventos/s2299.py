"""S-2299 - Desligamento.

Fonte: leiaute S-1.3. Tag: evtDeslig.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote


@dataclass
class InfoDeslig:
    mtv_deslig: str
    dt_deslig: str
    ind_pagto_api: str | None = None  # S ou N
    dt_proj_fim_api: str | None = None
    pens_alim: int | None = None
    perc_aliment: str | None = None
    vr_alim: str | None = None
    nr_proc_trab: str | None = None


@registrar("S-2299")
@dataclass
class EventoS2299(EventoBase):
    """Evento S-2299 — desligamento."""

    codigo = "S-2299"
    nome_evento = "evtDeslig"
    tag_evento = "evtDeslig"
    tag_info = "infoDeslig"
    categoria = EventoCategoria.NAO_PERIODICO
    grupo_lote = int(GrupoLote.NAO_PERIODICOS)

    cpf_trab: str | None = None
    matricula: str | None = None
    info_deslig: InfoDeslig | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta infoDeslig do S-2299.

        Args:
            elemento_info: Elemento ``infoDeslig``.

        Documentação:
            Leiaute S-2299 S-1.3.
        """
        # ideVinculo costuma ser irmao; quando tag_info=infoDeslig, gravamos ideVinculo
        # como previous sibling no envelope via campos no proprio infoDeslig pai.
        # Aqui incluimos cpf/matricula dentro de um ideVinculo inserido antes.
        pai = elemento_info.getparent()
        if pai is not None:
            ide = etree.Element("ideVinculo")
            add_texto(ide, "cpfTrab", self.cpf_trab, obrigatorio=True)
            add_texto(ide, "matricula", self.matricula)
            elemento_info.addprevious(ide)
        if self.info_deslig:
            d = self.info_deslig
            add_texto(elemento_info, "mtvDeslig", d.mtv_deslig, obrigatorio=True)
            add_texto(elemento_info, "dtDeslig", d.dt_deslig, obrigatorio=True)
            add_texto(elemento_info, "indPagtoAPI", d.ind_pagto_api)
            add_texto(elemento_info, "dtProjFimAPI", d.dt_proj_fim_api)
            add_texto(elemento_info, "pensAlim", d.pens_alim)
            add_texto(elemento_info, "percAliment", d.perc_aliment)
            add_texto(elemento_info, "vrAlim", d.vr_alim)
            add_texto(elemento_info, "nrProcTrab", d.nr_proc_trab)
