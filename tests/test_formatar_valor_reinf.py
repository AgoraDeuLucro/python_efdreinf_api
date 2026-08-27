from decimal import Decimal

import pytest

from py_reinf.xml_utils import formatar_valor_reinf


@pytest.mark.parametrize(
    "entrada,esperado",
    [
        (None, None),
        ("", None),
        ("   ", None),
        ("1500,00", "1500,00"),
        ("1500.00", "1500,00"),
        ("1.234,56", "1234,56"),
        (1500, "1500,00"),
        (1500.5, "1500,50"),
        (Decimal("22.5"), "22,50"),
        (0, "0,00"),
    ],
)
def test_formatar_valor_reinf(entrada, esperado):
    assert formatar_valor_reinf(entrada) == esperado


def test_formatar_valor_reinf_invalido():
    with pytest.raises(ValueError):
        formatar_valor_reinf("abc")
