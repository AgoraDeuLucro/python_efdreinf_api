import pytest
import requests_mock

from py_reinf.config import Ambiente
from py_reinf.esocial.config import SOAP_ACTIONS
from py_reinf.esocial.exceptions import ESocialSoapFaultError
from py_reinf.esocial.soap_client import ESocialSoapClient
from py_reinf.http_client import RetryConfig
from lxml import etree


URL = "https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/enviarloteeventos/WsEnviarLoteEventos.svc"


def test_post_soap_headers(certificado_teste):
    cliente = ESocialSoapClient(certificado_teste, Ambiente.PRODUCAO_RESTRITA)
    corpo = etree.Element("{http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/v1_1_0}EnviarLoteEventos")
    envelope = cliente.montar_envelope(
        corpo,
        xmlns_extra={"v1": "http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/v1_1_0"},
    )
    with requests_mock.Mocker() as m:
        m.post(URL, status_code=200, content=b"<ok/>")
        cliente.post_soap(URL, envelope, SOAP_ACTIONS["EnviarLoteEventos"])
        req = m.request_history[0]
        assert req.headers["Content-Type"].startswith("text/xml")
        assert "EnviarLoteEventos" in req.headers["SOAPAction"]


def test_soap_fault(certificado_teste):
    cliente = ESocialSoapClient(certificado_teste, Ambiente.PRODUCAO_RESTRITA)
    fault = b"""<?xml version="1.0"?>
    <soap:Envelope xmlns:soap="http://schemas.xmlsoap.org/soap/envelope/">
      <soap:Body>
        <soap:Fault>
          <faultcode>soap:Server</faultcode>
          <faultstring>erro teste</faultstring>
        </soap:Fault>
      </soap:Body>
    </soap:Envelope>"""
    corpo = etree.Element("x")
    envelope = cliente.montar_envelope(corpo)
    with requests_mock.Mocker() as m:
        m.post(URL, status_code=200, content=fault)
        with pytest.raises(ESocialSoapFaultError) as exc:
            cliente.post_soap(URL, envelope, SOAP_ACTIONS["EnviarLoteEventos"])
        assert "erro teste" in str(exc.value)


def test_retry_em_503(certificado_teste):
    cliente = ESocialSoapClient(
        certificado_teste,
        Ambiente.PRODUCAO_RESTRITA,
        retry_config=RetryConfig(max_tentativas=3, espera_inicial_s=0.01, fator_backoff=1.0),
    )
    corpo = etree.Element("x")
    envelope = cliente.montar_envelope(corpo)
    with requests_mock.Mocker() as m:
        m.post(URL, [{"status_code": 503, "content": b"x"}, {"status_code": 200, "content": b"<ok/>"}])
        out = cliente.post_soap(URL, envelope, SOAP_ACTIONS["EnviarLoteEventos"])
        assert out == b"<ok/>"
        assert m.call_count == 2
