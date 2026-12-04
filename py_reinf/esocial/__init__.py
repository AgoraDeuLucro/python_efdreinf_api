"""Subpacote eSocial (familia S) — SOAP 1.1 + eventos S."""

from .cliente import ESocialClient
from .download import DownloadEventos
from .envelope import IdeEmpregador, IdeEvento
from .eventos import REGISTRY, EventoBase, EventoCategoria, GrupoLote
from .exceptions import ESocialError
from .lote import LoteBuilder, ProtocoloLote, RetornoLote

__all__ = [
    "ESocialClient",
    "DownloadEventos",
    "IdeEmpregador",
    "IdeEvento",
    "REGISTRY",
    "EventoBase",
    "EventoCategoria",
    "GrupoLote",
    "ESocialError",
    "LoteBuilder",
    "ProtocoloLote",
    "RetornoLote",
]
