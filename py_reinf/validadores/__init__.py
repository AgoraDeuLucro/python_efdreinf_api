from .processo_administrativo import (
    calcular_digitos_verificadores,
    validar_processo_administrativo,
)
from .processo_judicial import (
    calcular_dv_judicial,
    validar_processo_judicial,
    verificar_processo_completo,
)
from .inscricao import (
    resolver_nr_insc_consulta,
    validar_cnpj,
    validar_cpf,
)

__all__ = [
    "calcular_digitos_verificadores",
    "validar_processo_administrativo",
    "calcular_dv_judicial",
    "validar_processo_judicial",
    "verificar_processo_completo",
    "resolver_nr_insc_consulta",
    "validar_cnpj",
    "validar_cpf",
]
