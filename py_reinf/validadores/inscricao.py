from ..config import NATUREZAS_JURIDICAS_ADM_PUBLICA_FEDERAL


def _calcular_dv_cnpj(cnpj_base: str, pesos: list[int]) -> int:
    soma = sum(int(d) * p for d, p in zip(cnpj_base, pesos))
    resto = soma % 11
    return 0 if resto < 2 else 11 - resto


def validar_cnpj(cnpj: str) -> bool:
    """Valida CNPJ (algoritmo modulo 11, uso interno)."""
    digitos = "".join(filter(str.isdigit, cnpj))
    if len(digitos) != 14 or len(set(digitos)) == 1:
        return False
    pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    pesos2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    d1 = _calcular_dv_cnpj(digitos[:12], pesos1)
    d2 = _calcular_dv_cnpj(digitos[:12] + str(d1), pesos2)
    return digitos[-2:] == f"{d1}{d2}"


def validar_cpf(cpf: str) -> bool:
    """Valida CPF (algoritmo modulo 11, uso interno)."""
    digitos = "".join(filter(str.isdigit, cpf))
    if len(digitos) != 11 or len(set(digitos)) == 1:
        return False
    for i in range(9, 11):
        soma = sum(int(digitos[j]) * (i + 1 - j) for j in range(i))
        dv = (soma * 10 % 11) % 10
        if int(digitos[i]) != dv:
            return False
    return True


def resolver_nr_insc_consulta(
    cnpj_completo: str, natureza_juridica: str | None = None
) -> str:
    """Retorna raiz de 8 posicoes ou CNPJ completo conforme secao 6.1 do manual."""
    digitos = "".join(filter(str.isdigit, cnpj_completo))
    if natureza_juridica in NATUREZAS_JURIDICAS_ADM_PUBLICA_FEDERAL:
        return digitos[:14].zfill(14)
    return digitos[:8].zfill(8)
