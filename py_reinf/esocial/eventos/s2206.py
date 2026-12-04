"""S-2206 - Alteracao de Contrato de Trabalho/Relacao Estatutaria.

Fonte: leiaute S-1.3 ate NT 08/2026. Tag: evtAltContratual.
"""

from __future__ import annotations

from dataclasses import dataclass

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote
from .s2200 import HorContratual, TP_JORNADA_VALIDOS


@registrar("S-2206")
@dataclass
class EventoS2206(EventoBase):
    """Evento S-2206 — alteracao contratual."""

    codigo = "S-2206"
    nome_evento = "evtAltContratual"
    tag_evento = "evtAltContratual"
    tag_info = "altContratual"
    categoria = EventoCategoria.NAO_PERIODICO
    grupo_lote = int(GrupoLote.NAO_PERIODICOS)

    cpf_trab: str | None = None
    matricula: str | None = None
    dt_alteracao: str | None = None
    cod_categ: int | None = None
    hor_contratual: HorContratual | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta alteracao contratual do S-2206.

        Args:
            elemento_info: Elemento ``altContratual``.

        Raises:
            ValueError: Se ``tp_jornada`` for invalido (NT 08/2026).

        Documentação:
            Leiaute S-2206 S-1.3 + NT 08/2026.
        """
        add_texto(elemento_info, "dtAlteracao", self.dt_alteracao, obrigatorio=True)
        vinculo = etree.SubElement(elemento_info, "vinculo")
        add_texto(vinculo, "cpfTrab", self.cpf_trab, obrigatorio=True)
        add_texto(vinculo, "matricula", self.matricula)
        info = etree.SubElement(elemento_info, "infoContrato")
        add_texto(info, "codCateg", self.cod_categ)
        if self.hor_contratual:
            hc = self.hor_contratual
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
