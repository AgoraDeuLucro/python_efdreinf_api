"""Categorias e grupos de eventos eSocial."""

from enum import IntEnum


class EventoCategoria(IntEnum):
    """Ordem de precedencia local para ordenacao no lote."""

    TABELA = 1
    NAO_PERIODICO = 2
    PERIODICO = 3
    EXCLUSAO = 4


class GrupoLote(IntEnum):
    """Grupo informado no atributo ``grupo`` de ``envioLoteEventos``.

    Documentação:
        Manual eSocial v1.16 §7.5 — 1 tabelas, 2 nao periodicos, 3 periodicos.
    """

    TABELAS = 1
    NAO_PERIODICOS = 2
    PERIODICOS = 3
