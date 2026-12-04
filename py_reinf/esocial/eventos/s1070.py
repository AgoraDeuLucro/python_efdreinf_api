"""S-1070 - Tabela de Processos Administrativos/Judiciais.

Fonte: leiaute S-1.3. Tag: evtTabProcesso.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Union

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote
from .s1000 import IdePeriodo


@dataclass
class IdeProcesso:
    tp_proc: int
    nr_proc: str
    ini_valid: str | None = None
    fim_valid: str | None = None


@dataclass
class DadosProc:
    ind_autoria: int | None = None
    ind_mat_proc: int | None = None
    observacao: str | None = None


@dataclass
class Inclusao:
    tp_proc: int
    nr_proc: str
    ide_periodo: IdePeriodo
    dados_proc: DadosProc | None = None


@dataclass
class Alteracao:
    tp_proc: int
    nr_proc: str
    ide_periodo: IdePeriodo
    dados_proc: DadosProc | None = None
    nova_validade: IdePeriodo | None = None


@dataclass
class Exclusao:
    tp_proc: int
    nr_proc: str
    ide_periodo: IdePeriodo


@registrar("S-1070")
@dataclass
class EventoS1070(EventoBase):
    """Evento S-1070 — tabela de processos."""

    codigo = "S-1070"
    nome_evento = "evtTabProcesso"
    tag_evento = "evtTabProcesso"
    tag_info = "infoProcesso"
    categoria = EventoCategoria.TABELA
    grupo_lote = int(GrupoLote.TABELAS)

    operacao: Union[Inclusao, Alteracao, Exclusao, None] = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta inclusao/alteracao/exclusao do S-1070.

        Args:
            elemento_info: Elemento ``infoProcesso``.

        Documentação:
            Leiaute S-1070 S-1.3.
        """
        if self.operacao is None:
            return
        nome = (
            "inclusao"
            if isinstance(self.operacao, Inclusao)
            else "alteracao"
            if isinstance(self.operacao, Alteracao)
            else "exclusao"
        )
        no = etree.SubElement(elemento_info, nome)
        ide = etree.SubElement(no, "ideProcesso")
        add_texto(ide, "tpProc", self.operacao.tp_proc, obrigatorio=True)
        add_texto(ide, "nrProc", self.operacao.nr_proc, obrigatorio=True)
        add_texto(ide, "iniValid", self.operacao.ide_periodo.ini_valid, obrigatorio=True)
        add_texto(ide, "fimValid", self.operacao.ide_periodo.fim_valid)
        if isinstance(self.operacao, (Inclusao, Alteracao)) and self.operacao.dados_proc:
            dados = etree.SubElement(no, "dadosProc")
            add_texto(dados, "indAutoria", self.operacao.dados_proc.ind_autoria)
            add_texto(dados, "indMatProc", self.operacao.dados_proc.ind_mat_proc)
            add_texto(dados, "observacao", self.operacao.dados_proc.observacao)
        if isinstance(self.operacao, Alteracao) and self.operacao.nova_validade:
            nv = etree.SubElement(no, "novaValidade")
            add_texto(nv, "iniValid", self.operacao.nova_validade.ini_valid, obrigatorio=True)
            add_texto(nv, "fimValid", self.operacao.nova_validade.fim_valid)
