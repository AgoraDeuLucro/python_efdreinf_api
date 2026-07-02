def _calcular_dv(digitos: str, peso_inicial: int) -> int:
    pesos = list(range(peso_inicial, peso_inicial + len(digitos)))
    total = sum(int(d) * p for d, p in zip(reversed(digitos), pesos))
    resto = total % 11
    return (11 - resto) % 10


def calcular_digitos_verificadores(numero_15_digitos: str) -> str:
    """Recebe os 15 digitos numericos do processo administrativo e retorna os 2 DV."""
    if not (numero_15_digitos.isdigit() and len(numero_15_digitos) == 15):
        raise ValueError("Numero de processo administrativo deve ter 15 digitos numericos.")
    d1 = _calcular_dv(numero_15_digitos, 2)
    d2 = _calcular_dv(numero_15_digitos + str(d1), 2)
    return f"{d1}{d2}"


def validar_processo_administrativo(numero_formatado: str) -> bool:
    """Valida numero no formato 00000.000000/0000-00 (17 digitos)."""
    limpo = "".join(filter(str.isdigit, numero_formatado))
    if len(limpo) != 17:
        return False
    base, dv_informado = limpo[:15], limpo[15:]
    return calcular_digitos_verificadores(base) == dv_informado
