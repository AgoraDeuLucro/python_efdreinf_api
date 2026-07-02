"""Registro de eventos EFD-Reinf."""

from typing import TYPE_CHECKING

REGISTRY: dict[str, type["EventoBase"]] = {}


def registrar(codigo: str):
    def decorator(classe):
        REGISTRY[codigo] = classe
        return classe
    return decorator


from .base import EventoBase
from .categorias import EventoCategoria
from . import r1000, r1050, r1070, r2010, r2020, r2030, r2040, r2050, r2055
from . import r2060, r2098, r2099, r3010, r4010, r4020, r4040, r4080, r4099
from . import r9000

__all__ = [
    "REGISTRY",
    "registrar",
    "EventoBase",
    "EventoCategoria",
    "r1000",
    "r1050",
    "r1070",
    "r2010",
    "r2020",
    "r2030",
    "r2040",
    "r2050",
    "r2055",
    "r2060",
    "r2098",
    "r2099",
    "r3010",
    "r4010",
    "r4020",
    "r4040",
    "r4080",
    "r4099",
    "r9000",
]
