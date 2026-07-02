from py_reinf.validadores.processo_administrativo import (
    calcular_digitos_verificadores,
    validar_processo_administrativo,
)


def test_exemplo_manual_1():
    assert calcular_digitos_verificadores("350410003872000") == "19"
    assert validar_processo_administrativo("35041.000387/2000-19")


def test_exemplo_manual_2():
    assert calcular_digitos_verificadores("040000014122000") == "26"
    assert validar_processo_administrativo("04000.001412/2000-26")
