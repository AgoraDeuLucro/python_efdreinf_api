from dataclasses import dataclass, field
from enum import IntEnum

from lxml import etree

from .config import (
    MAX_EVENTOS_POR_LOTE,
    MAX_TAMANHO_LOTE_BYTES,
    NAMESPACE_LOTE_ASSINCRONO,
)
from .eventos.base import EventoBase
from .eventos.categorias import EventoCategoria
from .exceptions import (
    FechamentoEmLoteMistoError,
    QuantidadeEventosExcedidaError,
    TamanhoLoteExcedidoError,
)
from .xml_utils import serializar_xml


class LoteBuilder:
    def __init__(self, eventos: list[EventoBase], respeitar_precedencia: bool = True):
        if len(eventos) > MAX_EVENTOS_POR_LOTE:
            raise QuantidadeEventosExcedidaError(
                f"Lote com {len(eventos)} eventos excede o maximo de {MAX_EVENTOS_POR_LOTE}."
            )
        if any(e.categoria == EventoCategoria.FECHAMENTO for e in eventos) and len(eventos) > 1:
            raise FechamentoEmLoteMistoError(
                "Eventos de fechamento devem ser enviados em lote separado (secao 7.2)."
            )
        self._eventos = (
            sorted(eventos, key=lambda e: e.categoria) if respeitar_precedencia else list(eventos)
        )
        self._xml_construido: bytes | None = None

    def construir_xml_assinado(self, assinar_fn) -> bytes:
        if self._xml_construido is not None:
            return self._xml_construido

        raiz_lote = etree.Element("Reinf", nsmap={None: NAMESPACE_LOTE_ASSINCRONO})
        lote_eventos = etree.SubElement(raiz_lote, "loteEventos")
        for evento in self._eventos:
            xml_evento = evento.montar_xml()
            xml_assinado = assinar_fn(xml_evento)
            evento_wrapper = etree.SubElement(lote_eventos, "evento", Id=evento.id_evento)
            evento_wrapper.append(xml_assinado)

        xml_final = serializar_xml(raiz_lote, com_declaracao=True)
        if len(xml_final) > MAX_TAMANHO_LOTE_BYTES:
            raise TamanhoLoteExcedidoError(
                f"Lote com {len(xml_final)} bytes excede o maximo de {MAX_TAMANHO_LOTE_BYTES}."
            )
        self._xml_construido = xml_final
        return xml_final


class CdRespostaLote(IntEnum):
    EM_PROCESSAMENTO = 1
    PROCESSADO_SUCESSO = 2
    PROCESSADO_COM_OCORRENCIAS = 3
    REJEITADO_ENVIO = 7
    CONSULTA_COM_OCORRENCIAS = 8
    LOTE_NAO_ENCONTRADO = 9
    ERRO_INTERNO = 99


@dataclass
class ProtocoloLote:
    numero_protocolo: str
    cd_resposta: CdRespostaLote
    xml_bruto: bytes


@dataclass
class OcorrenciaEvento:
    codigo: str
    descricao: str
    tipo: str | None = None
    localizacao: str | None = None


@dataclass
class RetornoEventoLote:
    id_evento: str
    nr_recibo: str | None
    ocorrencias: list[OcorrenciaEvento] = field(default_factory=list)


@dataclass
class RetornoLote:
    numero_protocolo: str
    cd_resposta: CdRespostaLote
    eventos: list[RetornoEventoLote]
    xml_bruto: bytes
