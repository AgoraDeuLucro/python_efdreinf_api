"""R-1070 - Tabela de Processos Administrativos/Judiciais.

Fonte: R-1070-evtTabProcesso-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico).
"""

from dataclasses import dataclass, field
from typing import Union

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class InfoSusp:
    """Informacoes de suspensao de exigibilidade de tributos (1..50 ocorrencias)."""

    ind_susp: str  # "01".."13"|"90"|"92"
    dt_decisao: str  # AAAA-MM-DD
    ind_deposito: str  # "S" ou "N"
    cod_susp: str | None = None


@dataclass
class DadosProcJud:
    """Informacoes complementares do processo judicial."""

    uf_vara: str
    cod_munic: int  # codigo IBGE do municipio (7 digitos)
    id_vara: str


@dataclass
class IdeProcesso:
    """Identificacao do processo (inclusao/alteracao)."""

    tp_proc: int  # 1 ou 2
    nr_proc: str
    ini_valid: str  # AAAA-MM
    fim_valid: str | None = None  # AAAA-MM
    ind_autoria: int | None = None  # 1 ou 2
    info_susp: list[InfoSusp] = field(default_factory=list)  # minOccurs=1, maxOccurs=50
    dados_proc_jud: DadosProcJud | None = None


@dataclass
class IdeProcessoExclusao:
    """Identificacao do processo (exclusao) - somente dados de identificacao/validade."""

    tp_proc: int  # 1 ou 2
    nr_proc: str
    ini_valid: str  # AAAA-MM
    fim_valid: str | None = None  # AAAA-MM


@dataclass
class NovaValidade:
    ini_valid: str  # AAAA-MM
    fim_valid: str | None = None  # AAAA-MM


@dataclass
class Inclusao:
    ide_processo: IdeProcesso


@dataclass
class Alteracao:
    ide_processo: IdeProcesso
    nova_validade: NovaValidade | None = None


@dataclass
class Exclusao:
    ide_processo: IdeProcessoExclusao


@registrar("R-1070")
@dataclass
class EventoR1070(EventoBase):
    codigo = "R-1070"
    nome_evento = "evtTabProcesso"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtTabProcesso"
    tag_info = "infoProcesso"
    categoria = EventoCategoria.TABELA

    operacao: Union[Inclusao, Alteracao, Exclusao, None] = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if isinstance(self.operacao, Inclusao):
            op = etree.SubElement(elemento_info, "inclusao")
            self._montar_ide_processo(op, self.operacao.ide_processo)
        elif isinstance(self.operacao, Alteracao):
            op = etree.SubElement(elemento_info, "alteracao")
            self._montar_ide_processo(op, self.operacao.ide_processo)
            if self.operacao.nova_validade:
                nv = etree.SubElement(op, "novaValidade")
                add_texto(nv, "iniValid", self.operacao.nova_validade.ini_valid, obrigatorio=True)
                add_texto(nv, "fimValid", self.operacao.nova_validade.fim_valid)
        elif isinstance(self.operacao, Exclusao):
            op = etree.SubElement(elemento_info, "exclusao")
            self._montar_ide_processo_exclusao(op, self.operacao.ide_processo)

    @staticmethod
    def _montar_ide_processo(pai: etree._Element, ide: IdeProcesso) -> None:
        ip = etree.SubElement(pai, "ideProcesso")
        add_texto(ip, "tpProc", ide.tp_proc, obrigatorio=True)
        add_texto(ip, "nrProc", ide.nr_proc, obrigatorio=True)
        add_texto(ip, "iniValid", ide.ini_valid, obrigatorio=True)
        add_texto(ip, "fimValid", ide.fim_valid)
        add_texto(ip, "indAutoria", ide.ind_autoria)
        for susp in ide.info_susp:
            is_elem = etree.SubElement(ip, "infoSusp")
            add_texto(is_elem, "codSusp", susp.cod_susp)
            add_texto(is_elem, "indSusp", susp.ind_susp, obrigatorio=True)
            add_texto(is_elem, "dtDecisao", susp.dt_decisao, obrigatorio=True)
            add_texto(is_elem, "indDeposito", susp.ind_deposito, obrigatorio=True)
        if ide.dados_proc_jud:
            dpj = etree.SubElement(ip, "dadosProcJud")
            add_texto(dpj, "ufVara", ide.dados_proc_jud.uf_vara, obrigatorio=True)
            add_texto(dpj, "codMunic", ide.dados_proc_jud.cod_munic, obrigatorio=True)
            add_texto(dpj, "idVara", ide.dados_proc_jud.id_vara, obrigatorio=True)

    @staticmethod
    def _montar_ide_processo_exclusao(pai: etree._Element, ide: IdeProcessoExclusao) -> None:
        ip = etree.SubElement(pai, "ideProcesso")
        add_texto(ip, "tpProc", ide.tp_proc, obrigatorio=True)
        add_texto(ip, "nrProc", ide.nr_proc, obrigatorio=True)
        add_texto(ip, "iniValid", ide.ini_valid, obrigatorio=True)
        add_texto(ip, "fimValid", ide.fim_valid)
