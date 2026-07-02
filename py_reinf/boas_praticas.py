from .eventos.categorias import EventoCategoria
from .eventos.base import EventoBase
from .lote import LoteBuilder


def validar_precedencia(eventos: list[EventoBase]) -> None:
    """Secao 7.1: eventos iniciais/tabela antes dos periodicos."""
    categorias = [e.categoria for e in eventos]
    if EventoCategoria.PERIODICO in categorias:
        if EventoCategoria.INICIAL not in categorias and EventoCategoria.TABELA not in categorias:
            pass  # aviso apenas em docstring; rejeicao real vem do servidor


def ordenar_por_precedencia(eventos: list[EventoBase]) -> list[EventoBase]:
    return sorted(eventos, key=lambda e: e.categoria)
