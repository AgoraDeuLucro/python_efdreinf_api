"""R-2099 - Fechamento dos Eventos Periodicos.

Fonte: R-2099-evtFechamento-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtFechaEvPer".

Estrutura oficial do XSD (evtFechaEvPer):
    ideEvento (perApur, tpAmb, procEmi, verProc)
    ideContri (tpInsc, nrInsc)
    ideRespInf (opcional; nmResp, cpfResp, telefone?, email?)
    infoFech (evtServTm, evtServPr, evtAssDespRec, evtAssDespRep, evtComProd,
              evtCPRB, evtAquis)

"infoFech" NAO referencia estruturas completas de outros eventos (evtServTm, evtServPr
etc.) - cada um desses 7 campos e apenas um indicador simples "S"/"N" (xs:string com
pattern "S|N") informando se o contribuinte movimentou aquele tipo de evento periodico
no periodo de apuracao. E, portanto, um bloco de "totalizacao por indicadores", nao um
aninhamento de dataclasses complexas.

"perApur" pertence a `ideEvento` e ja e suportado nativamente por
``py_reinf.envelope.IdeEvento`` (campo `per_apur`) -- basta preenche-lo ao construir o
`IdeEvento` passado para este evento. "ideRespInf" e IRMAO de "infoFech" (nao filho);
como a arquitetura do framework so cria automaticamente o elemento de conteudo
(`tag_info` = "infoFech") como ULTIMO filho de "evt", este modulo usa
`elemento_info.addprevious(...)` para inserir "ideRespInf" imediatamente antes dele
quando presente.
"""

from dataclasses import dataclass

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class IdeRespInf:
    """Responsavel pelas informacoes prestadas no fechamento (opcional)."""

    nm_resp: str
    cpf_resp: str
    telefone: str | None = None
    email: str | None = None


@dataclass
class InfoFech:
    """Indicadores "S"/"N" de movimento por tipo de evento periodico no periodo."""

    evt_serv_tm: str
    evt_serv_pr: str
    evt_ass_desp_rec: str
    evt_ass_desp_rep: str
    evt_com_prod: str
    evt_cprb: str
    evt_aquis: str


@registrar("R-2099")
@dataclass
class EventoR2099(EventoBase):
    codigo = "R-2099"
    nome_evento = "evtFechamento"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtFechaEvPer"
    tag_info = "infoFech"
    categoria = EventoCategoria.FECHAMENTO

    ide_resp_inf: IdeRespInf | None = None
    info_fech: InfoFech | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if self.ide_resp_inf:
            ide_resp_inf_elem = etree.Element("ideRespInf")
            add_texto(ide_resp_inf_elem, "nmResp", self.ide_resp_inf.nm_resp, obrigatorio=True)
            add_texto(ide_resp_inf_elem, "cpfResp", self.ide_resp_inf.cpf_resp, obrigatorio=True)
            add_texto(ide_resp_inf_elem, "telefone", self.ide_resp_inf.telefone)
            add_texto(ide_resp_inf_elem, "email", self.ide_resp_inf.email)
            elemento_info.addprevious(ide_resp_inf_elem)

        if self.info_fech:
            add_texto(elemento_info, "evtServTm", self.info_fech.evt_serv_tm, obrigatorio=True)
            add_texto(elemento_info, "evtServPr", self.info_fech.evt_serv_pr, obrigatorio=True)
            add_texto(
                elemento_info, "evtAssDespRec", self.info_fech.evt_ass_desp_rec, obrigatorio=True
            )
            add_texto(
                elemento_info, "evtAssDespRep", self.info_fech.evt_ass_desp_rep, obrigatorio=True
            )
            add_texto(elemento_info, "evtComProd", self.info_fech.evt_com_prod, obrigatorio=True)
            add_texto(elemento_info, "evtCPRB", self.info_fech.evt_cprb, obrigatorio=True)
            add_texto(elemento_info, "evtAquis", self.info_fech.evt_aquis, obrigatorio=True)
