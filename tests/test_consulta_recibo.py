from py_reinf.consulta_recibo.endpoints import ENDPOINTS


def test_endpoints_r4010_variacoes():
    assert "semCpfBeneficiario" in ENDPOINTS["R-4010-SEM-CPF"].template_path
    assert "semCnpjBeneficiario" in ENDPOINTS["R-4020-SEM-CNPJ"].template_path


def test_total_endpoints():
    assert len(ENDPOINTS) == 20
