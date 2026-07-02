"""R-4099 - Fechamento dos Eventos Periodicos (DIRF).

Fonte: R-4099-evt4099FechamentoDirf-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtFech" (o nome "evt4099FechamentoDirf" e usado
apenas como sufixo do namespace/nome de arquivo do XSD).

Nota de implementacao: o campo "perApur" de ideEvento ja e suportado nativamente por
``py_reinf.envelope.IdeEvento`` (campo `per_apur`) -- basta preenche-lo ao construir o
`IdeEvento` passado para este evento. O grupo opcional "ideRespInf" (irmao IMEDIATAMENTE
ANTERIOR a "infoFech") e inserido via `elemento_info.addprevious(...)` dentro de
`montar_conteudo_especifico`.
"""

from dataclasses import dataclass

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class IdeRespInf:
    """Responsavel pelas informacoes prestadas (grupo irmao de ideContri/infoFech)."""

    nm_resp: str
    cpf_resp: str
    telefone: str | None = None
    email: str | None = None


@registrar("R-4099")
@dataclass
class EventoR4099(EventoBase):
    codigo = "R-4099"
    nome_evento = "evt4099FechamentoDirf"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtFech"
    tag_info = "infoFech"
    categoria = EventoCategoria.FECHAMENTO

    ide_resp_inf: IdeRespInf | None = None
    fech_ret: int | None = None  # 0 = reabertura, 1 = fechamento (minOccurs=1 no XSD)

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if self.ide_resp_inf is not None:
            ide_resp_inf_el = etree.Element("ideRespInf")
            add_texto(ide_resp_inf_el, "nmResp", self.ide_resp_inf.nm_resp, obrigatorio=True)
            add_texto(ide_resp_inf_el, "cpfResp", self.ide_resp_inf.cpf_resp, obrigatorio=True)
            add_texto(ide_resp_inf_el, "telefone", self.ide_resp_inf.telefone)
            add_texto(ide_resp_inf_el, "email", self.ide_resp_inf.email)
            elemento_info.addprevious(ide_resp_inf_el)

        add_texto(elemento_info, "fechRet", self.fech_ret, obrigatorio=True)
