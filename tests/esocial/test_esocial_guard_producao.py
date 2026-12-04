import pytest

from py_reinf.config import Ambiente
from py_reinf.esocial.cliente import ESocialClient
from py_reinf.esocial.config import (
    BASE_URLS,
    ENV_ALLOW_PRODUCAO,
    ENV_ALLOW_PRODUCAO_RESTRITA,
)
from py_reinf.esocial.exceptions import ESocialProducaoBloqueadaError


def test_urls_producao_nao_usadas_sem_flag(certificado_teste, ide_transmissor, monkeypatch):
    monkeypatch.delenv(ENV_ALLOW_PRODUCAO, raising=False)
    with pytest.raises(ESocialProducaoBloqueadaError):
        ESocialClient(
            certificado_teste,
            Ambiente.PRODUCAO,
            ide_transmissor,
        )
    assert "webservices.envio.esocial.gov.br" in BASE_URLS[Ambiente.PRODUCAO]["enviar_lote"]


def test_producao_restrita_bloqueada_sem_env(certificado_teste, ide_transmissor, monkeypatch):
    monkeypatch.delenv(ENV_ALLOW_PRODUCAO_RESTRITA, raising=False)
    with pytest.raises(ESocialProducaoBloqueadaError):
        ESocialClient(
            certificado_teste,
            Ambiente.PRODUCAO_RESTRITA,
            ide_transmissor,
        )
