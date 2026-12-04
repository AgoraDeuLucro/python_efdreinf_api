"""S-1010 - Tabela de Rubricas.

Fonte: leiaute S-1.3. Tag: evtTabRubrica.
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
class IdeRubrica:
    cod_rubr: str
    ide_tab_rubr: str


@dataclass
class DadosRubrica:
    dsc_rubr: str
    nat_rubr: int
    tp_rubr: int
    cod_inc_cp: str | None = None
    cod_inc_irrf: str | None = None
    cod_inc_fgts: str | None = None
    observacao: str | None = None


@dataclass
class Inclusao:
    ide_rubrica: IdeRubrica
    dados_rubrica: DadosRubrica
    ide_periodo: IdePeriodo


@dataclass
class Alteracao:
    ide_rubrica: IdeRubrica
    dados_rubrica: DadosRubrica
    ide_periodo: IdePeriodo
    nova_validade: IdePeriodo | None = None


@dataclass
class Exclusao:
    ide_rubrica: IdeRubrica
    ide_periodo: IdePeriodo


@registrar("S-1010")
@dataclass
class EventoS1010(EventoBase):
    """Evento S-1010 — tabela de rubricas."""

    codigo = "S-1010"
    nome_evento = "evtTabRubrica"
    tag_evento = "evtTabRubrica"
    tag_info = "infoRubrica"
    categoria = EventoCategoria.TABELA
    grupo_lote = int(GrupoLote.TABELAS)

    operacao: Union[Inclusao, Alteracao, Exclusao, None] = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta inclusao/alteracao/exclusao do S-1010.

        Args:
            elemento_info: Elemento ``infoRubrica``.

        Documentação:
            Leiaute S-1010 S-1.3.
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
        ide = etree.SubElement(no, "ideRubrica")
        add_texto(ide, "codRubr", self.operacao.ide_rubrica.cod_rubr, obrigatorio=True)
        add_texto(ide, "ideTabRubr", self.operacao.ide_rubrica.ide_tab_rubr, obrigatorio=True)
        per = etree.SubElement(no, "idePeriodo")
        add_texto(per, "iniValid", self.operacao.ide_periodo.ini_valid, obrigatorio=True)
        add_texto(per, "fimValid", self.operacao.ide_periodo.fim_valid)
        if isinstance(self.operacao, (Inclusao, Alteracao)):
            dados = etree.SubElement(no, "dadosRubrica")
            d = self.operacao.dados_rubrica
            add_texto(dados, "dscRubr", d.dsc_rubr, obrigatorio=True)
            add_texto(dados, "natRubr", d.nat_rubr, obrigatorio=True)
            add_texto(dados, "tpRubr", d.tp_rubr, obrigatorio=True)
            add_texto(dados, "codIncCP", d.cod_inc_cp)
            add_texto(dados, "codIncIRRF", d.cod_inc_irrf)
            add_texto(dados, "codIncFGTS", d.cod_inc_fgts)
            add_texto(dados, "observacao", d.observacao)
        if isinstance(self.operacao, Alteracao) and self.operacao.nova_validade:
            nv = etree.SubElement(no, "novaValidade")
            add_texto(nv, "iniValid", self.operacao.nova_validade.ini_valid, obrigatorio=True)
            add_texto(nv, "fimValid", self.operacao.nova_validade.fim_valid)
