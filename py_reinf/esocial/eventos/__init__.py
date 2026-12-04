"""REGISTRY e registro dos eventos S (eSocial)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable, TypeVar

if TYPE_CHECKING:
    from .base import EventoBase

REGISTRY: dict[str, type["EventoBase"]] = {}

T = TypeVar("T", bound=type)


def registrar(codigo: str) -> Callable[[T], T]:
    """Decorator que registra a classe do evento no ``REGISTRY``.

    Args:
        codigo: Codigo do evento (ex.: ``S-1000``).

    Returns:
        Decorator que devolve a classe inalterada apos o registro.

    Documentação:
        Mesmo padrao de ``py_reinf.eventos.registrar``.
    """

    def decorator(classe: T) -> T:
        REGISTRY[codigo] = classe  # type: ignore[assignment]
        return classe

    return decorator


from .base import EventoBase
from .categorias import EventoCategoria, GrupoLote
from . import s1000, s1005, s1010, s1070
from . import s2200, s2206, s2299, s2300, s2399
from . import s1200, s1210, s1299
from . import s3000

__all__ = [
    "REGISTRY",
    "registrar",
    "EventoBase",
    "EventoCategoria",
    "GrupoLote",
    "s1000",
    "s1005",
    "s1010",
    "s1070",
    "s2200",
    "s2206",
    "s2299",
    "s2300",
    "s2399",
    "s1200",
    "s1210",
    "s1299",
    "s3000",
]
