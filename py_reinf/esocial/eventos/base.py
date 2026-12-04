"""Classe base dos eventos da familia S (eSocial)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import ClassVar

from lxml import etree

from py_reinf.identificador import gerador_padrao
from py_reinf.xml_utils import serializar_xml

from ..config import NAMESPACE_EVT_VERSAO
from ..envelope import EnvelopeEventoESocial, IdeEmpregador, IdeEvento
from .categorias import EventoCategoria, GrupoLote


@dataclass(kw_only=True)
class EventoBase(ABC):
    """Classe base de todo evento eSocial (familia S).

    Usa ``kw_only=True`` para permitir campos obrigatorios nas subclasses sem
    conflito de ordem com ``id_evento`` opcional.

    Attributes:
        ide_evento: Bloco ideEvento.
        ide_empregador: Bloco ideEmpregador.
        id_evento: Id de 36 posicoes (gerado no modo eSocial se omitido).
    """

    ide_evento: IdeEvento
    ide_empregador: IdeEmpregador
    id_evento: str | None = field(default=None)

    codigo: ClassVar[str]
    nome_evento: ClassVar[str]
    versao_leiaute: ClassVar[str] = NAMESPACE_EVT_VERSAO
    tag_evento: ClassVar[str]
    tag_info: ClassVar[str | None]
    categoria: ClassVar[EventoCategoria]
    grupo_lote: ClassVar[int]

    def __post_init__(self):
        if self.id_evento is None:
            self.id_evento = gerador_padrao.gerar(
                self.ide_empregador.tp_insc,
                self.ide_empregador.nr_insc,
                modo="esocial",
            )

    @abstractmethod
    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Preenche o conteudo especifico do leiaute no elemento ``infoXXXX``.

        Args:
            elemento_info: Elemento pai onde gravar as tags de negocio.

        Documentação:
            Leiaute S-1.3 correspondente ao ``codigo`` do evento.
        """
        raise NotImplementedError

    def montar_xml(self) -> etree._Element:
        """Monta o XML do evento (ainda sem assinatura).

        Returns:
            Elemento raiz ``eSocial``.

        Documentação:
            Manual eSocial v1.16 §8.
        """
        return EnvelopeEventoESocial().montar(self)

    def serializar(self) -> bytes:
        """Serializa o XML do evento sem declaracao XML.

        Returns:
            Bytes UTF-8 do evento.
        """
        return serializar_xml(self.montar_xml())
