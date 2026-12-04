"""S-1299 - Fechamento dos Eventos Periodicos.

Fonte: leiaute S-1.3. Tag: evtFechaEvPer.
Suporta indicativo de ``sem movimento``.
"""

from __future__ import annotations

from dataclasses import dataclass

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote


@dataclass
class InfoFech:
    """Indicadores de fechamento.

    ``evt_remun``, ``evt_pgtos``, ``evt_com_prod``, ``evt_contrat_av_np``,
    ``evt_info_compl_per``: ``S`` ou ``N``.

    Para periodo **sem movimento**, tipicamente todos os indicadores de eventos
    periodicos sao ``N`` e ``comp_sem_mov_to`` informa o primeiro periodo sem
    movimento (AAAA-MM), conforme leiaute S-1299.
    """

    evt_remun: str  # S ou N
    evt_pgtos: str
    evt_com_prod: str
    evt_contrat_av_np: str
    evt_info_compl_per: str
    ind_exc_apur_link: str | None = None
    trans_dctf_web: str | None = None
    nao_valid: str | None = None
    comp_sem_mov_to: str | None = None  # AAAA-MM — sem movimento


@registrar("S-1299")
@dataclass
class EventoS1299(EventoBase):
    """Evento S-1299 — fechamento dos periodicos (inclui sem movimento)."""

    codigo = "S-1299"
    nome_evento = "evtFechaEvPer"
    tag_evento = "evtFechaEvPer"
    tag_info = "infoFech"
    categoria = EventoCategoria.PERIODICO
    grupo_lote = int(GrupoLote.PERIODICOS)

    info_fech: InfoFech | None = None

    @classmethod
    def sem_movimento(
        cls,
        ide_evento,
        ide_empregador,
        comp_sem_mov_to: str,
    ) -> "EventoS1299":
        """Factory para fechamento de periodo sem movimento.

        Args:
            ide_evento: Bloco ideEvento (deve conter perApur).
            ide_empregador: Bloco ideEmpregador.
            comp_sem_mov_to: Primeira competencia sem movimento (AAAA-MM).

        Returns:
            Instancia de ``EventoS1299`` com indicadores ``N``.

        Documentação:
            Leiaute S-1299 — competencia sem movimento.
        """
        return cls(
            ide_evento=ide_evento,
            ide_empregador=ide_empregador,
            info_fech=InfoFech(
                evt_remun="N",
                evt_pgtos="N",
                evt_com_prod="N",
                evt_contrat_av_np="N",
                evt_info_compl_per="N",
                comp_sem_mov_to=comp_sem_mov_to,
            ),
        )

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta infoFech do S-1299.

        Args:
            elemento_info: Elemento ``infoFech``.

        Documentação:
            Leiaute S-1299 S-1.3 (incl. sem movimento).
        """
        if self.info_fech is None:
            return
        f = self.info_fech
        add_texto(elemento_info, "evtRemun", f.evt_remun, obrigatorio=True)
        add_texto(elemento_info, "evtPgtos", f.evt_pgtos, obrigatorio=True)
        add_texto(elemento_info, "evtComProd", f.evt_com_prod, obrigatorio=True)
        add_texto(elemento_info, "evtContratAvNP", f.evt_contrat_av_np, obrigatorio=True)
        add_texto(elemento_info, "evtInfoComplPer", f.evt_info_compl_per, obrigatorio=True)
        add_texto(elemento_info, "indExcApurLink", f.ind_exc_apur_link)
        add_texto(elemento_info, "transDCTFWeb", f.trans_dctf_web)
        add_texto(elemento_info, "naoValid", f.nao_valid)
        add_texto(elemento_info, "compSemMovto", f.comp_sem_mov_to)
