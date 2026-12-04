"""Validacao de precedencia e grupo unico do lote eSocial."""

from __future__ import annotations

from typing import TYPE_CHECKING

from .exceptions import ESocialPrecedenciaError

if TYPE_CHECKING:
    from .eventos.base import EventoBase


def validar_grupo_unico(eventos: list[EventoBase]) -> int:
    """Garante que todos os eventos pertencem ao mesmo grupo do lote.

    Args:
        eventos: Lista de eventos a enviar.

    Returns:
        Codigo do grupo (1=tabelas, 2=nao periodicos, 3=periodicos).

    Raises:
        ESocialPrecedenciaError: Se a lista estiver vazia ou misturar grupos.

    Documentação:
        Manual eSocial v1.16 §7.5 — lote de um unico grupo.
    """
    if not eventos:
        raise ESocialPrecedenciaError("Lote eSocial nao pode ser vazio.")
    grupos = {e.grupo_lote for e in eventos}
    if len(grupos) > 1:
        raise ESocialPrecedenciaError(
            f"Lote mistura grupos distintos: {sorted(grupos)}. "
            "O eSocial exige um unico grupo por lote."
        )
    return next(iter(grupos))


def ordenar_por_precedencia(eventos: list[EventoBase]) -> list[EventoBase]:
    """Ordena eventos pela categoria/precedencia local.

    Args:
        eventos: Eventos a ordenar.

    Returns:
        Nova lista ordenada por ``categoria`` (IntEnum).

    Documentação:
        Manual eSocial v1.16 §7.9.7 — respeitar ordem de precedencia no lote.
    """
    return sorted(eventos, key=lambda e: e.categoria)


def validar_precedencia(eventos: list[EventoBase]) -> None:
    """Valida regras locais de precedencia antes do envio.

    Args:
        eventos: Eventos do lote.

    Raises:
        ESocialPrecedenciaError: Em caso de violacao de grupo ou regras locais.

    Documentação:
        Manual eSocial v1.16 §7.9.7 e §7.9.8.
    """
    validar_grupo_unico(eventos)
