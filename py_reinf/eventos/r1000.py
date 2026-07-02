"""R-1000 - Informacoes do Contribuinte.

Fonte: R-1000-evtInfoContribuinte-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtInfoContri" (o nome "evtInfoContribuinte" e
usado apenas como sufixo do namespace/nome de arquivo do XSD).
"""

from dataclasses import dataclass, field
from typing import Union

from lxml import etree

from ..config import Ambiente
from ..envelope import IdeContribuinte, IdeEvento
from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class IdePeriodo:
    """Periodo de validade das informacoes (AAAA-MM)."""

    ini_valid: str
    fim_valid: str | None = None


@dataclass
class Contato:
    nm_ctt: str
    cpf_ctt: str
    fone_fixo: str | None = None
    fone_cel: str | None = None
    email: str | None = None


@dataclass
class SoftHouse:
    cnpj_soft_house: str
    nm_razao: str
    nm_cont: str
    telefone: str | None = None
    email: str | None = None


@dataclass
class InfoEFR:
    ide_efr: str  # "S" ou "N"
    cnpj_efr: str | None = None


@dataclass
class InfoCadastro:
    class_trib: str
    ind_escrituracao: int  # 0 ou 1
    ind_desoneracao: int  # 0 ou 1
    ind_acordo_isen_multa: int  # 0 ou 1
    contato: Contato
    ind_sit_pj: int | None = None  # 0..4
    ind_uniao: int | None = None  # 0 ou 1
    dt_transf_fins_lucr: str | None = None
    dt_obito: str | None = None
    ind_pert_irrf: str | None = None  # "S"
    soft_house: list[SoftHouse] = field(default_factory=list)
    info_efr: InfoEFR | None = None


@dataclass
class Inclusao:
    ide_periodo: IdePeriodo
    info_cadastro: InfoCadastro


@dataclass
class Alteracao:
    ide_periodo: IdePeriodo
    info_cadastro: InfoCadastro
    nova_validade: IdePeriodo | None = None


@dataclass
class Exclusao:
    ide_periodo: IdePeriodo


@registrar("R-1000")
@dataclass
class EventoR1000(EventoBase):
    codigo = "R-1000"
    nome_evento = "evtInfoContribuinte"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtInfoContri"
    tag_info = "infoContri"
    categoria = EventoCategoria.INICIAL

    operacao: Union[Inclusao, Alteracao, Exclusao, None] = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if isinstance(self.operacao, Inclusao):
            op = etree.SubElement(elemento_info, "inclusao")
            self._montar_ide_periodo(op, self.operacao.ide_periodo)
            self._montar_info_cadastro(op, self.operacao.info_cadastro)
        elif isinstance(self.operacao, Alteracao):
            op = etree.SubElement(elemento_info, "alteracao")
            self._montar_ide_periodo(op, self.operacao.ide_periodo)
            self._montar_info_cadastro(op, self.operacao.info_cadastro)
            if self.operacao.nova_validade:
                nv = etree.SubElement(op, "novaValidade")
                add_texto(nv, "iniValid", self.operacao.nova_validade.ini_valid, obrigatorio=True)
                add_texto(nv, "fimValid", self.operacao.nova_validade.fim_valid)
        elif isinstance(self.operacao, Exclusao):
            op = etree.SubElement(elemento_info, "exclusao")
            self._montar_ide_periodo(op, self.operacao.ide_periodo)

    @staticmethod
    def _montar_ide_periodo(pai: etree._Element, periodo: IdePeriodo) -> None:
        ide_periodo = etree.SubElement(pai, "idePeriodo")
        add_texto(ide_periodo, "iniValid", periodo.ini_valid, obrigatorio=True)
        add_texto(ide_periodo, "fimValid", periodo.fim_valid)

    @staticmethod
    def _montar_info_cadastro(pai: etree._Element, info: InfoCadastro) -> None:
        ic = etree.SubElement(pai, "infoCadastro")
        add_texto(ic, "classTrib", info.class_trib, obrigatorio=True)
        add_texto(ic, "indEscrituracao", info.ind_escrituracao, obrigatorio=True)
        add_texto(ic, "indDesoneracao", info.ind_desoneracao, obrigatorio=True)
        add_texto(ic, "indAcordoIsenMulta", info.ind_acordo_isen_multa, obrigatorio=True)
        add_texto(ic, "indSitPJ", info.ind_sit_pj)
        add_texto(ic, "indUniao", info.ind_uniao)
        add_texto(ic, "dtTransfFinsLucr", info.dt_transf_fins_lucr)
        add_texto(ic, "dtObito", info.dt_obito)
        add_texto(ic, "indPertIRRF", info.ind_pert_irrf)
        contato = etree.SubElement(ic, "contato")
        add_texto(contato, "nmCtt", info.contato.nm_ctt, obrigatorio=True)
        add_texto(contato, "cpfCtt", info.contato.cpf_ctt, obrigatorio=True)
        add_texto(contato, "foneFixo", info.contato.fone_fixo)
        add_texto(contato, "foneCel", info.contato.fone_cel)
        add_texto(contato, "email", info.contato.email)
        for sh in info.soft_house:
            sh_elem = etree.SubElement(ic, "softHouse")
            add_texto(sh_elem, "cnpjSoftHouse", sh.cnpj_soft_house, obrigatorio=True)
            add_texto(sh_elem, "nmRazao", sh.nm_razao, obrigatorio=True)
            add_texto(sh_elem, "nmCont", sh.nm_cont, obrigatorio=True)
            add_texto(sh_elem, "telefone", sh.telefone)
            add_texto(sh_elem, "email", sh.email)
        if info.info_efr:
            efr = etree.SubElement(ic, "infoEFR")
            add_texto(efr, "ideEFR", info.info_efr.ide_efr, obrigatorio=True)
            add_texto(efr, "cnpjEFR", info.info_efr.cnpj_efr)

    @classmethod
    def para_limpar_base_producao_restrita(cls, tp_insc: int, nr_insc: str) -> "EventoR1000":
        """Helper para a secao 8.5 do Manual do Desenvolvedor (Limpar base em Producao
        Restrita): verProc="RemoverContribuinte" e classTrib="00"."""
        return cls(
            ide_evento=IdeEvento(
                tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="RemoverContribuinte"
            ),
            ide_contri=IdeContribuinte(tp_insc=tp_insc, nr_insc=nr_insc),
            operacao=Inclusao(
                ide_periodo=IdePeriodo(ini_valid="2000-01"),
                info_cadastro=InfoCadastro(
                    class_trib="00",
                    ind_escrituracao=0,
                    ind_desoneracao=0,
                    ind_acordo_isen_multa=0,
                    contato=Contato(nm_ctt="", cpf_ctt="00000000000"),
                ),
            ),
        )
