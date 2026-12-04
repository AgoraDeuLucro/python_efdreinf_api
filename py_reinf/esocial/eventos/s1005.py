"""S-1005 - Tabela de Estabelecimentos, Obras ou Unidades de Orgaos Publicos.

Fonte: leiaute S-1.3. Tag: evtTabEstab.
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
class IdeEstab:
    tp_insc: int
    nr_insc: str


@dataclass
class DadosEstab:
    cnae_prep: str
    cnpj_resp: str | None = None
    aliq_gilrat: str | None = None
    fap: str | None = None


@dataclass
class Inclusao:
    ide_estab: IdeEstab
    dados_estab: DadosEstab
    ide_periodo: IdePeriodo


@dataclass
class Alteracao:
    ide_estab: IdeEstab
    dados_estab: DadosEstab
    ide_periodo: IdePeriodo
    nova_validade: IdePeriodo | None = None


@dataclass
class Exclusao:
    ide_estab: IdeEstab
    ide_periodo: IdePeriodo


@registrar("S-1005")
@dataclass
class EventoS1005(EventoBase):
    """Evento S-1005 — tabela de estabelecimentos."""

    codigo = "S-1005"
    nome_evento = "evtTabEstab"
    tag_evento = "evtTabEstab"
    tag_info = "infoEstab"
    categoria = EventoCategoria.TABELA
    grupo_lote = int(GrupoLote.TABELAS)

    operacao: Union[Inclusao, Alteracao, Exclusao, None] = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta inclusao/alteracao/exclusao do S-1005.

        Args:
            elemento_info: Elemento ``infoEstab``.

        Documentação:
            Leiaute S-1005 S-1.3.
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
        ide = etree.SubElement(no, "ideEstab")
        add_texto(ide, "tpInsc", self.operacao.ide_estab.tp_insc, obrigatorio=True)
        add_texto(ide, "nrInsc", self.operacao.ide_estab.nr_insc, obrigatorio=True)
        per = etree.SubElement(no, "idePeriodo")
        add_texto(per, "iniValid", self.operacao.ide_periodo.ini_valid, obrigatorio=True)
        add_texto(per, "fimValid", self.operacao.ide_periodo.fim_valid)
        if isinstance(self.operacao, (Inclusao, Alteracao)):
            dados = etree.SubElement(no, "dadosEstab")
            add_texto(dados, "cnaePrep", self.operacao.dados_estab.cnae_prep, obrigatorio=True)
            add_texto(dados, "cnpjResp", self.operacao.dados_estab.cnpj_resp)
            add_texto(dados, "aliqGilrat", self.operacao.dados_estab.aliq_gilrat)
            add_texto(dados, "fap", self.operacao.dados_estab.fap)
        if isinstance(self.operacao, Alteracao) and self.operacao.nova_validade:
            nv = etree.SubElement(no, "novaValidade")
            add_texto(nv, "iniValid", self.operacao.nova_validade.ini_valid, obrigatorio=True)
            add_texto(nv, "fimValid", self.operacao.nova_validade.fim_valid)
