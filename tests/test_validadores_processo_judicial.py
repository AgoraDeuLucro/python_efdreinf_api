import pytest

from py_reinf.validadores.processo_judicial import (
    calcular_dv_judicial,
    validar_processo_judicial,
    verificar_processo_completo,
)


def _montar_numero(n_parte1, ano, segmento, tribunal, origem):
    base_18 = f"{n_parte1}{ano}{segmento}{tribunal}{origem}"
    dv = calcular_dv_judicial(base_18)
    return f"{n_parte1}-{dv}.{ano}.{segmento}.{tribunal}.{origem}", dv


def test_calcular_dv_judicial_tamanho_invalido():
    with pytest.raises(ValueError):
        calcular_dv_judicial("123")


def test_processo_judicial_valido():
    numero, _ = _montar_numero("0000001", "2024", "8", "26", "0001")
    assert validar_processo_judicial(numero)
    assert verificar_processo_completo(numero)


def test_processo_judicial_dv_incorreto():
    numero, dv = _montar_numero("0000001", "2024", "8", "26", "0001")
    dv_errado = "00" if dv != "00" else "01"
    corrompido = numero.replace(f"-{dv}.", f"-{dv_errado}.")
    assert not validar_processo_judicial(corrompido)


def test_processo_judicial_segmento_proibido():
    numero, _ = _montar_numero("0000001", "2024", "5", "26", "0001")
    assert not validar_processo_judicial(numero)


def test_processo_judicial_tamanho_invalido():
    assert not validar_processo_judicial("123")
    assert not verificar_processo_completo("123")
