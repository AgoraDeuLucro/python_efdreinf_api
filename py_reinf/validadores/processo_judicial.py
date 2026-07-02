def calcular_dv_judicial(numero_18_digitos: str) -> str:
    """Calcula DV de processo judicial (modulo 97 base 10, ISO 7064)."""
    if not (numero_18_digitos.isdigit() and len(numero_18_digitos) == 18):
        raise ValueError("Numero base do processo judicial deve ter 18 digitos numericos.")
    n = int(numero_18_digitos + "00")
    resto = n % 97
    dv = 98 - resto
    return f"{dv:02d}"


def validar_processo_judicial(numero_formatado: str) -> bool:
    """Valida formato NNNNNNN-DD.AAAA.J.TR.OOOO."""
    limpo = "".join(filter(str.isdigit, numero_formatado))
    if len(limpo) != 20:
        return False
    n_parte1, dv_informado, resto = limpo[:7], limpo[7:9], limpo[9:]
    ano, segmento_justica, tribunal, origem = resto[:4], resto[4], resto[5:7], resto[7:]

    if segmento_justica in {"2", "5", "6", "7", "9"}:
        return False

    base_18 = n_parte1 + ano + segmento_justica + tribunal + origem
    return calcular_dv_judicial(base_18) == dv_informado


def verificar_processo_completo(numero_formatado: str) -> bool:
    """Verificacao final: numero completo com DV deve ter modulo 97 igual a 1.

    O digito verificador aparece no meio do numero formatado (NNNNNNN-DD.AAAA.J.TR.OOOO),
    mas o teste da ISO 7064 (mod 97-10) exige o DV ao final da sequencia; por isso os
    digitos sao reordenados para NNNNNNN+AAAA+J+TR+OOOO+DD antes do calculo.
    """
    limpo = "".join(filter(str.isdigit, numero_formatado))
    if len(limpo) != 20:
        return False
    n_parte1, dv, resto = limpo[:7], limpo[7:9], limpo[9:]
    ano, segmento_justica, tribunal, origem = resto[:4], resto[4], resto[5:7], resto[7:]
    sequencia_iso = n_parte1 + ano + segmento_justica + tribunal + origem + dv
    return int(sequencia_iso) % 97 == 1
