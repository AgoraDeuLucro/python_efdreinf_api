"""S-2200 - Cadastramento Inicial do Vinculo e Admissao/Ingresso de Trabalhador.

Fonte: leiaute S-1.3 ate NT 08/2026. Tag: evtAdmissao.
Inclui tpJornada 13 a 19 (NT 08/2026).
"""

from __future__ import annotations

from dataclasses import dataclass, field

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote

# Valores validos de tpJornada apos NT 08/2026 (2-7, 9, 13-19)
TP_JORNADA_VALIDOS = frozenset({2, 3, 4, 5, 6, 7, 9, 13, 14, 15, 16, 17, 18, 19})


@dataclass
class HorContratual:
    """Informacoes do horario de trabalho (horContratual).

    tp_jornada aceita 13..19 conforme NT 08/2026.
    """

    tp_jornada: int
    dsc_jorn: str | None = None
    tmp_parc: int | None = None
    qtd_hrs_sem: str | None = None
    hor_noturno: str | None = None  # S ou N


@dataclass
class Vinculo:
    tp_reg_trab: int
    tp_reg_prev: int
    dt_adm: str
    cod_categ: int
    matricula: str | None = None
    nr_rec_trab_ant: str | None = None
    cad_ini: str | None = None  # S ou N
    hor_contratual: HorContratual | None = None


@dataclass
class Trabalhador:
    cpf_trab: str
    nm_trab: str
    sexo: str
    raca_cor: int
    grau_instr: str
    dt_nascto: str
    pais_nascto: str | None = None
    pais_nac: str | None = None


@registrar("S-2200")
@dataclass
class EventoS2200(EventoBase):
    """Evento S-2200 — admissao / cadastramento inicial."""

    codigo = "S-2200"
    nome_evento = "evtAdmissao"
    tag_evento = "evtAdmissao"
    tag_info = None  # trabalhador e vinculo sao filhos diretos de evtAdmissao
    categoria = EventoCategoria.NAO_PERIODICO
    grupo_lote = int(GrupoLote.NAO_PERIODICOS)

    trabalhador: Trabalhador | None = None
    vinculo: Vinculo | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta trabalhador e vinculo do S-2200.

        Args:
            elemento_info: Elemento ``evtAdmissao`` (tag_info=None).

        Raises:
            ValueError: Se ``tp_jornada`` estiver fora dos valores da NT 08/2026.

        Documentação:
            Leiaute S-2200 S-1.3 + NT 08/2026 (tpJornada 13-19).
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
            add_texto(nasc, "paisNascto", self.trabalhador.pais_nascto)
            add_texto(nasc, "paisNac", self.trabalhador.pais_nac)
        if self.vinculo:
            v = etree.SubElement(elemento_info, "vinculo")
            add_texto(v, "matricula", self.vinculo.matricula)
            add_texto(v, "tpRegTrab", self.vinculo.tp_reg_trab, obrigatorio=True)
            add_texto(v, "tpRegPrev", self.vinculo.tp_reg_prev, obrigatorio=True)
            add_texto(v, "cadIni", self.vinculo.cad_ini)
            info = etree.SubElement(v, "infoContrato")
            add_texto(info, "codCateg", self.vinculo.cod_categ, obrigatorio=True)
            add_texto(info, "dtAdm", self.vinculo.dt_adm, obrigatorio=True)
            if self.vinculo.hor_contratual:
                hc = self.vinculo.hor_contratual
                if hc.tp_jornada not in TP_JORNADA_VALIDOS:
                    raise ValueError(
                        f"tpJornada={hc.tp_jornada} invalido. "
                        f"Valores: {sorted(TP_JORNADA_VALIDOS)} (NT 08/2026)."
                    )
                hor = etree.SubElement(info, "horContratual")
                add_texto(hor, "qtdHrsSem", hc.qtd_hrs_sem)
                add_texto(hor, "tpJornada", hc.tp_jornada, obrigatorio=True)
                add_texto(hor, "tmpParc", hc.tmp_parc)
                add_texto(hor, "horNoturno", hc.hor_noturno)
                add_texto(hor, "dscJorn", hc.dsc_jorn)
