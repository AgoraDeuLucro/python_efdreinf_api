"""S-1000 - Informacoes do Empregador/Contribuinte/Orgao Publico.

Fonte: leiaute S-1.3 (ate NT 08/2026). Tag: evtInfoEmpregador.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Union

from lxml import etree

from py_reinf.xml_utils import add_texto

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote


@dataclass
class IdePeriodo:
    """Periodo de validade (AAAA-MM)."""

    ini_valid: str
    fim_valid: str | None = None


@dataclass
class DadosIsencao:
    ide_min_lei: str
    nr_certif: str
    dt_emis_certif: str
    dt_venc_certif: str
    nr_prot_renov: str | None = None
    dt_prot_renov: str | None = None
    dt_dou: str | None = None
    pag_dou: int | None = None


@dataclass
class InfoCadastro:
    class_trib: str
    ind_coop: int | None = None
    ind_constr: int | None = None
    ind_des_folha: int | None = None
    ind_opc_cp: int | None = None
    ind_porte: str | None = None
    ind_opt_reg_eletron: int | None = None
    cnpj_efr: str | None = None
    dados_isencao: DadosIsencao | None = None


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


@registrar("S-1000")
@dataclass
class EventoS1000(EventoBase):
    """Evento S-1000 — informacoes do empregador."""

    codigo = "S-1000"
    nome_evento = "evtInfoEmpregador"
    tag_evento = "evtInfoEmpregador"
    tag_info = "infoEmpregador"
    categoria = EventoCategoria.TABELA
    grupo_lote = int(GrupoLote.TABELAS)

    operacao: Union[Inclusao, Alteracao, Exclusao, None] = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Monta inclusao/alteracao/exclusao do S-1000.

        Args:
            elemento_info: Elemento ``infoEmpregador``.

        Documentação:
            Leiaute S-1000 S-1.3.
        """
        if self.operacao is None:
            return
        if isinstance(self.operacao, Inclusao):
            no = etree.SubElement(elemento_info, "inclusao")
            self._periodo(no, self.operacao.ide_periodo)
            self._cadastro(no, self.operacao.info_cadastro)
        elif isinstance(self.operacao, Alteracao):
            no = etree.SubElement(elemento_info, "alteracao")
            self._periodo(no, self.operacao.ide_periodo)
            self._cadastro(no, self.operacao.info_cadastro)
            if self.operacao.nova_validade:
                nv = etree.SubElement(no, "novaValidade")
                add_texto(nv, "iniValid", self.operacao.nova_validade.ini_valid, obrigatorio=True)
                add_texto(nv, "fimValid", self.operacao.nova_validade.fim_valid)
        elif isinstance(self.operacao, Exclusao):
            no = etree.SubElement(elemento_info, "exclusao")
            self._periodo(no, self.operacao.ide_periodo)

    def _periodo(self, pai: etree._Element, periodo: IdePeriodo) -> None:
        ide = etree.SubElement(pai, "idePeriodo")
        add_texto(ide, "iniValid", periodo.ini_valid, obrigatorio=True)
        add_texto(ide, "fimValid", periodo.fim_valid)

    def _cadastro(self, pai: etree._Element, info: InfoCadastro) -> None:
        cad = etree.SubElement(pai, "infoCadastro")
        add_texto(cad, "classTrib", info.class_trib, obrigatorio=True)
        add_texto(cad, "indCoop", info.ind_coop)
        add_texto(cad, "indConstr", info.ind_constr)
        add_texto(cad, "indDesFolha", info.ind_des_folha)
        add_texto(cad, "indOpcCP", info.ind_opc_cp)
        add_texto(cad, "indPorte", info.ind_porte)
        add_texto(cad, "indOptRegEletron", info.ind_opt_reg_eletron)
        add_texto(cad, "cnpjEFR", info.cnpj_efr)
        if info.dados_isencao:
            di = etree.SubElement(cad, "dadosIsencao")
            d = info.dados_isencao
            add_texto(di, "ideMinLei", d.ide_min_lei, obrigatorio=True)
            add_texto(di, "nrCertif", d.nr_certif, obrigatorio=True)
            add_texto(di, "dtEmisCertif", d.dt_emis_certif, obrigatorio=True)
            add_texto(di, "dtVencCertif", d.dt_venc_certif, obrigatorio=True)
            add_texto(di, "nrProtRenov", d.nr_prot_renov)
            add_texto(di, "dtProtRenov", d.dt_prot_renov)
            add_texto(di, "dtDou", d.dt_dou)
            add_texto(di, "pagDou", d.pag_dou)
