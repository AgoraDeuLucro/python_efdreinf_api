from py_reinf.config import Ambiente
from py_reinf.esocial.config import (
    BASE_URLS,
    MAX_EVENTOS_POR_LOTE,
    MAX_ITENS_DOWNLOAD,
    SOAP_ACTIONS,
)


def test_limites():
    assert MAX_EVENTOS_POR_LOTE == 50
    assert MAX_ITENS_DOWNLOAD == 50


def test_urls_producao_restrita():
    urls = BASE_URLS[Ambiente.PRODUCAO_RESTRITA]
    assert "producaorestrita" in urls["enviar_lote"]
    assert urls["enviar_lote"].startswith("https://")


def test_soap_actions_completas():
    assert "EnviarLoteEventos" in SOAP_ACTIONS["EnviarLoteEventos"]
    assert "ConsultarLoteEventos" in SOAP_ACTIONS["ConsultarLoteEventos"]
    assert "PorId" in SOAP_ACTIONS["SolicitarDownloadEventosPorId"]
