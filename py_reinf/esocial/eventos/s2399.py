"""S-2399 - Trabalhador Sem Vinculo de Emprego/Estatutario - Termino.

Fonte: leiaute S-1.3. Tag: evtTSVTermino.
"""

from __future__ import annotations

from dataclasses import dataclass

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote


@dataclass
class InfoTSVTermino:
    dt_term: str
    mtv_deslig_tsv: str | None = None
    pens_alim: int | None = None
    perc_aliment: str | None = None
    vr_alim: str | None = None
    nr_proc_trab: str | None = None


@registrar("S-2399")
@dataclass
class EventoS2399(EventoBase):
    """Evento S-2399 — termino de TSV."""

    codigo = "S-2399"
    nome_evento = "evtTSVTermino"
    tag_evento = "evtTSVTermino"
    tag_info = "infoTSVTermino"
    categoria = EventoCategoria.NAO_PERIODICO
    grupo_lote = int(GrupoLote.NAO_PERIODICOS)

    cpf_trab: str | None = None
    matricula: str | None = None
    info_tsv_termino: InfoTSVTermino | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta infoTSVTermino do S-2399.

        Args:
            elemento_info: Elemento ``infoTSVTermino``.

        Documentação:
            Leiaute S-2399 S-1.3.
        """
        pai = elemento_info.getparent()
        if pai is not None:
            ide = etree.Element("ideTrabSemVinculo")
            add_texto(ide, "cpfTrab", self.cpf_trab, obrigatorio=True)
            add_texto(ide, "matricula", self.matricula)
            elemento_info.addprevious(ide)
        if self.info_tsv_termino:
            d = self.info_tsv_termino
            add_texto(elemento_info, "dtTerm", d.dt_term, obrigatorio=True)
            add_texto(elemento_info, "mtvDesligTSV", d.mtv_deslig_tsv)
            add_texto(elemento_info, "pensAlim", d.pens_alim)
            add_texto(elemento_info, "percAliment", d.perc_aliment)
            add_texto(elemento_info, "vrAlim", d.vr_alim)
            add_texto(elemento_info, "nrProcTrab", d.nr_proc_trab)
