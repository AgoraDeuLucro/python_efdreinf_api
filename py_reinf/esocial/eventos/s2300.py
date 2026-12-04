"""S-2300 - Trabalhador Sem Vinculo de Emprego/Estatutario - Inicio.

Fonte: leiaute S-1.3. Tag: evtTSVInicio.
"""

from __future__ import annotations

from dataclasses import dataclass

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote
from .s2200 import Trabalhador


@dataclass
class InfoTSVInicio:
    cod_categ: int
    dt_inicio: str
    cad_ini: str | None = None
    matricula: str | None = None
    nr_proc_trab: str | None = None


@registrar("S-2300")
@dataclass
class EventoS2300(EventoBase):
    """Evento S-2300 — inicio de TSV."""

    codigo = "S-2300"
    nome_evento = "evtTSVInicio"
    tag_evento = "evtTSVInicio"
    tag_info = None
    categoria = EventoCategoria.NAO_PERIODICO
    grupo_lote = int(GrupoLote.NAO_PERIODICOS)

    trabalhador: Trabalhador | None = None
    info_tsv_inicio: InfoTSVInicio | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta trabalhador e infoTSVInicio.

        Args:
            elemento_info: Elemento ``evtTSVInicio``.

        Documentação:
            Leiaute S-2300 S-1.3.
        """
        if self.trabalhador:
            t = etree.SubElement(elemento_info, "trabalhador")
            add_texto(t, "cpfTrab", self.trabalhador.cpf_trab, obrigatorio=True)
            add_texto(t, "nmTrab", self.trabalhador.nm_trab, obrigatorio=True)
            add_texto(t, "sexo", self.trabalhador.sexo, obrigatorio=True)
            add_texto(t, "racaCor", self.trabalhador.raca_cor, obrigatorio=True)
            add_texto(t, "grauInstr", self.trabalhador.grau_instr, obrigatorio=True)
            nasc = etree.SubElement(t, "nascimento")
            add_texto(nasc, "dtNascto", self.trabalhador.dt_nascto, obrigatorio=True)
        if self.info_tsv_inicio:
            info = etree.SubElement(elemento_info, "infoTSVInicio")
            add_texto(info, "cadIni", self.info_tsv_inicio.cad_ini)
            add_texto(info, "matricula", self.info_tsv_inicio.matricula)
            add_texto(info, "codCateg", self.info_tsv_inicio.cod_categ, obrigatorio=True)
            add_texto(info, "dtInicio", self.info_tsv_inicio.dt_inicio, obrigatorio=True)
            add_texto(info, "nrProcTrab", self.info_tsv_inicio.nr_proc_trab)
