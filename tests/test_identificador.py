import re

from freezegun import freeze_time

from py_reinf.identificador import GeradorIdEvento, _ID_PATTERN


@freeze_time("2014-02-02 13:42:47")
def test_gerar_id_evento_cnpj_numerico():
    gerador = GeradorIdEvento()
    id_evt = gerador.gerar(1, "33390170000189")
    assert id_evt == "ID1333901700001892014020213424700001"
    assert _ID_PATTERN.match(id_evt)


@freeze_time("2014-02-02 13:42:47")
def test_gerar_id_evento_cpf():
    gerador = GeradorIdEvento()
    id_evt = gerador.gerar(2, "12345678901")
    assert id_evt.startswith("ID2")
    assert _ID_PATTERN.match(id_evt)


@freeze_time("2014-02-02 13:42:47")
def test_gerar_id_evento_cnpj_alfanumerico():
    gerador = GeradorIdEvento()
    id_evt = gerador.gerar(1, "12ABC34500019")
    assert _ID_PATTERN.match(id_evt)
    assert len(id_evt) == 36


@freeze_time("2014-02-02 13:42:47")
def test_sequencial_mesmo_segundo():
    gerador = GeradorIdEvento()
    id1 = gerador.gerar(1, "33390170000189")
    id2 = gerador.gerar(1, "33390170000189")
    assert id1.endswith("00001")
    assert id2.endswith("00002")


def test_padding_cpf():
    gerador = GeradorIdEvento()
    with freeze_time("2014-02-02 13:42:47"):
        id_evt = gerador.gerar(2, "123")
    # bloco alfanumerico (12) = "123" + 9 zeros; dv = "00"
    assert id_evt[3:15] == "123000000000"
    assert id_evt[15:17] == "00"
