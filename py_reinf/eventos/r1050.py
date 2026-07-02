"""R-1050 - Tabela de Entidades Ligadas.

Fonte: R-1050-evt1050TabLig-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtTabLig" (o nome "evt1050TabLig" e
usado apenas como sufixo do namespace/nome de arquivo do XSD).
"""

from dataclasses import dataclass
from typing import Union

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class IdeEntLig:
    """Identificacao da entidade ligada (inclusao/alteracao)."""

    tp_ent_lig: int  # 1..4
    cnpj_lig: str
    ini_valid: str  # AAAA-MM
    fim_valid: str | None = None  # AAAA-MM


@dataclass
class IdeEntLigExclusao:
    """Identificacao da entidade ligada (exclusao) - sem tpEntLig."""

    cnpj_lig: str
    ini_valid: str  # AAAA-MM
    fim_valid: str | None = None  # AAAA-MM


@dataclass
class NovaValidade:
    ini_valid: str  # AAAA-MM
    fim_valid: str | None = None  # AAAA-MM


@dataclass
class Inclusao:
    ide_ent_lig: IdeEntLig


@dataclass
class Alteracao:
    ide_ent_lig: IdeEntLig
    nova_validade: NovaValidade | None = None


@dataclass
class Exclusao:
    ide_ent_lig: IdeEntLigExclusao


@registrar("R-1050")
@dataclass
class EventoR1050(EventoBase):
    codigo = "R-1050"
    nome_evento = "evt1050TabLig"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtTabLig"
    tag_info = "infoLig"
    categoria = EventoCategoria.TABELA

    operacao: Union[Inclusao, Alteracao, Exclusao, None] = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if isinstance(self.operacao, Inclusao):
            op = etree.SubElement(elemento_info, "inclusao")
            self._montar_ide_ent_lig(op, self.operacao.ide_ent_lig)
        elif isinstance(self.operacao, Alteracao):
            op = etree.SubElement(elemento_info, "alteracao")
            self._montar_ide_ent_lig(op, self.operacao.ide_ent_lig)
            if self.operacao.nova_validade:
                nv = etree.SubElement(op, "novaValidade")
                add_texto(nv, "iniValid", self.operacao.nova_validade.ini_valid, obrigatorio=True)
                add_texto(nv, "fimValid", self.operacao.nova_validade.fim_valid)
        elif isinstance(self.operacao, Exclusao):
            op = etree.SubElement(elemento_info, "exclusao")
            self._montar_ide_ent_lig_exclusao(op, self.operacao.ide_ent_lig)

    @staticmethod
    def _montar_ide_ent_lig(pai: etree._Element, ide: IdeEntLig) -> None:
        iel = etree.SubElement(pai, "ideEntLig")
        add_texto(iel, "tpEntLig", ide.tp_ent_lig, obrigatorio=True)
        add_texto(iel, "cnpjLig", ide.cnpj_lig, obrigatorio=True)
        add_texto(iel, "iniValid", ide.ini_valid, obrigatorio=True)
        add_texto(iel, "fimValid", ide.fim_valid)

    @staticmethod
    def _montar_ide_ent_lig_exclusao(pai: etree._Element, ide: IdeEntLigExclusao) -> None:
        iel = etree.SubElement(pai, "ideEntLig")
        add_texto(iel, "cnpjLig", ide.cnpj_lig, obrigatorio=True)
        add_texto(iel, "iniValid", ide.ini_valid, obrigatorio=True)
        add_texto(iel, "fimValid", ide.fim_valid)
