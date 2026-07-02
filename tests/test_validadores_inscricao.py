from py_reinf.validadores.inscricao import (
    resolver_nr_insc_consulta,
    validar_cnpj,
    validar_cpf,
)


def test_validar_cnpj_valido():
    assert validar_cnpj("33.390.170/0001-89")
    assert validar_cnpj("33390170000189")


def test_validar_cnpj_invalido():
    assert not validar_cnpj("33390170000188")
    assert not validar_cnpj("11111111111111")
    assert not validar_cnpj("123")


def test_validar_cpf_valido():
    assert validar_cpf("529.982.247-25")
    assert validar_cpf("52998224725")


def test_validar_cpf_invalido():
    assert not validar_cpf("52998224724")
    assert not validar_cpf("00000000000")
    assert not validar_cpf("123")


def test_resolver_nr_insc_padrao_usa_raiz_8():
    assert resolver_nr_insc_consulta("33390170000189") == "33390170"


def test_resolver_nr_insc_adm_publica_federal_usa_14():
    # natureza juridica de administracao publica federal -> CNPJ completo (14)
    assert resolver_nr_insc_consulta("33390170000189", "101-5") == "33390170000189"


def test_resolver_nr_insc_com_mascara():
    assert resolver_nr_insc_consulta("33.390.170/0001-89") == "33390170"
