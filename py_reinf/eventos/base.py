from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import ClassVar

from lxml import etree

from ..envelope import EnvelopeEvento, IdeContribuinte, IdeEvento
from ..identificador import gerador_padrao
from ..xml_utils import serializar_xml
from .categorias import EventoCategoria


@dataclass(kw_only=True)
class EventoBase(ABC):
    """Classe base de todo evento EFD-Reinf.

    Usa `kw_only=True` para que todos os campos desta classe base (incluindo os que tem
    valor padrao, como `id_evento`) sejam sempre passados por nome. Isso permite que
    subclasses concretas (eventos rXXXX) adicionem campos obrigatorios (sem valor padrao)
    sem violar a regra do Python de que "non-default argument nao pode seguir default
    argument" em dataclasses -- os campos kw-only da base sao reordenados para o final da
    assinatura de `__init__` automaticamente pelo modulo `dataclasses`.
    """

    ide_evento: IdeEvento
    ide_contri: IdeContribuinte
    id_evento: str | None = field(default=None)

    codigo: ClassVar[str]
    nome_evento: ClassVar[str]
    versao_leiaute: ClassVar[str]
    tag_evento: ClassVar[str]
    # Alguns eventos (ex.: R-2030, R-2040) nao possuem um elemento "info{Nome}" separado
    # apos "ideContri" -- todo o conteudo especifico fica aninhado dentro do proprio
    # "ideContri" (ver `montar_conteudo_ide_contri`). Nesses casos, `tag_info = None`.
    tag_info: ClassVar[str | None]
    categoria: ClassVar[EventoCategoria]

    def __post_init__(self):
        if self.id_evento is None:
            self.id_evento = gerador_padrao.gerar(
                self.ide_contri.tp_insc, self.ide_contri.nr_insc
            )

    def montar_conteudo_ide_contri(self, elemento_ide_contri: etree._Element) -> None:
        """Hook opcional para eventos cujo XSD aninha conteudo adicional dentro de
        `ideContri` (ao inves de um elemento `info{Nome}` irmao). No-op por padrao."""
        return None

    @abstractmethod
    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        raise NotImplementedError

    def montar_xml(self) -> etree._Element:
        return EnvelopeEvento().montar(self)

    def serializar(self) -> bytes:
        return serializar_xml(self.montar_xml())
