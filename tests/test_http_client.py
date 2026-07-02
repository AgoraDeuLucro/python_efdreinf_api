import requests_mock

from py_reinf.certificado import CertificadoA1
from py_reinf.config import Ambiente
from py_reinf.exceptions import LoteRejeitadoError, RateLimitError
from py_reinf.http_client import ReinfHttpClient


def test_http_422_envio(certificado_teste: CertificadoA1):
    client = ReinfHttpClient(certificado_teste, Ambiente.PRODUCAO_RESTRITA)
    with requests_mock.Mocker() as m:
        m.post(
            "https://pre-reinf.receita.economia.gov.br/recepcao/lotes",
            status_code=422,
            content=b"<erro/>",
        )
        try:
            client.post_xml(
                "https://pre-reinf.receita.economia.gov.br/recepcao/lotes",
                b"<lote/>",
                contexto="envio",
            )
            assert False
        except LoteRejeitadoError as exc:
            assert exc.status_code == 422


def test_http_429_retry(certificado_teste: CertificadoA1):
    client = ReinfHttpClient(certificado_teste, Ambiente.PRODUCAO_RESTRITA)
    with requests_mock.Mocker() as m:
        m.post(
            "https://pre-reinf.receita.economia.gov.br/recepcao/lotes",
            [
                {"status_code": 429, "content": b""},
                {"status_code": 201, "content": b"<ok/>"},
            ],
        )
        response = client.post_xml(
            "https://pre-reinf.receita.economia.gov.br/recepcao/lotes",
            b"<lote/>",
            contexto="envio",
        )
        assert response.status_code == 201
