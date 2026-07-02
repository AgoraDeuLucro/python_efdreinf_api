"""R-2098 - Reabertura dos Eventos Periodicos.

Fonte: R-2098-evtReabreEvPer-v2_01_02.xsd (pacote XSD EFD-Reinf v2.1.2 - CNPJ
Alfanumerico). A tag raiz real do evento e "evtReabreEvPer".

Estrutura oficial do XSD (evtReabreEvPer):
    ideEvento (perApur, tpAmb, procEmi, verProc)
    ideContri (tpInsc, nrInsc)

O XSD oficial deste evento NAO possui nenhum elemento de conteudo ("info...") alem de
ideEvento/ideContri: todo o dado especifico (perApur) fica dentro de ideEvento. O campo
`per_apur` ja e suportado nativamente por ``py_reinf.envelope.IdeEvento`` -- basta
preenche-lo ao construir o `IdeEvento` passado para este evento (`tag_info = None` pois
nao ha elemento de conteudo separado).
"""

from dataclasses import dataclass

from lxml import etree

from . import registrar
from .base import EventoBase
from .categorias import EventoCategoria


@registrar("R-2098")
@dataclass
class EventoR2098(EventoBase):
    codigo = "R-2098"
    nome_evento = "evtReabreEvPer"
    versao_leiaute = "v2_01_02"
    tag_evento = "evtReabreEvPer"
    tag_info = None
    categoria = EventoCategoria.FECHAMENTO

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        # Nao ha elemento de conteudo para este evento: "perApur" e emitido dentro de
        # "ideEvento" automaticamente por EnvelopeEvento a partir de
        # `self.ide_evento.per_apur`.
        return None
