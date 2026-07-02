"""R-9000 - Evento de Exclusao.

Fonte: R-9000-evtExclusao-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtExclusao".

Este evento nao consta no manual original do desenvolvedor consultado na fase
inicial do projeto, mas esta presente nos XSDs oficiais e deve ser suportado.
Diferente de R-2098/R-2099/R-3010, sua estrutura segue exatamente o padrao
"simples" da arquitetura do framework: ideEvento (tpAmb, procEmi, verProc) e
ideContri (tpInsc, nrInsc) sao os campos padrao criados automaticamente por
EnvelopeEvento, e "infoExclusao" e um elemento de conteudo real (nao um
placeholder), contendo os dados do evento a ser excluido.
"""

from dataclasses import dataclass

from lxml import etree

from ..xml_utils import add_texto
from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@dataclass
class InfoExclusao:
    """Identifica o evento a ser excluido. Padrao de tpEvento: "R-9999"."""

    tp_evento: str
    nr_rec_evt: str
    per_apur: str  # AAAA-MM ou AAAA-MM-DD


@registrar("R-9000")
@dataclass
class EventoR9000(EventoBase):
    codigo = "R-9000"
    nome_evento = "evtExclusao"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtExclusao"
    tag_info = "infoExclusao"
    categoria = EventoCategoria.EXCLUSAO

    info_exclusao: InfoExclusao | None = None

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        if self.info_exclusao:
            add_texto(elemento_info, "tpEvento", self.info_exclusao.tp_evento, obrigatorio=True)
            add_texto(elemento_info, "nrRecEvt", self.info_exclusao.nr_rec_evt, obrigatorio=True)
            add_texto(elemento_info, "perApur", self.info_exclusao.per_apur, obrigatorio=True)
