from freezegun import freeze_time

from py_reinf.identificador import GeradorIdEvento, _ID_PATTERN, _ID_PATTERN_ESOCIAL


@freeze_time("2014-02-02 13:42:47")
def test_modo_esocial_raiz_com_zeros():
    gerador = GeradorIdEvento()
    # CNPJ base (8) + zeros a direita ate 14 — evita erro 609
    id_evt = gerador.gerar(1, "12345678", modo="esocial")
    assert id_evt == "ID1123456780000002014020213424700001"
    assert _ID_PATTERN_ESOCIAL.match(id_evt)
    assert len(id_evt) == 36


@freeze_time("2014-02-02 13:42:47")
def test_modo_reinf_inalterado():
    gerador = GeradorIdEvento()
    id_evt = gerador.gerar(1, "33390170000189")
    assert id_evt == "ID1333901700001892014020213424700001"
    assert _ID_PATTERN.match(id_evt)


@freeze_time("2014-02-02 13:42:47")
def test_exemplo_manual_esocial_cpf():
    gerador = GeradorIdEvento()
    id_evt = gerador.gerar(2, "33390170000189", modo="esocial")
    assert id_evt == "ID2333901700001892014020213424700001"
