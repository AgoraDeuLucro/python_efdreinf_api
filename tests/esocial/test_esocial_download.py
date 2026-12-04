import pytest
import requests_mock

from py_reinf.config import Ambiente
from py_reinf.esocial.cliente import ESocialClient
from py_reinf.esocial.config import BASE_URLS
from py_reinf.esocial.download import parse_retorno_identificadores, parse_retorno_download
from py_reinf.esocial.exceptions import ESocialQuantidadeEventosExcedidaError


RESP_IDENT = b"""<?xml version="1.0"?>
<eSocial>
  <retornoConsultaIdentificadoresEvts>
    <status><cdResposta>201</cdResposta><descResposta>ok</descResposta></status>
    <retornoIdentificadoresEvts>
      <qtdeTotEvtsConsulta>2</qtdeTotEvtsConsulta>
      <dhUltimoEvtRetornado>2026-01-01T12:00:00</dhUltimoEvtRetornado>
      <identificadoresEvts>
        <identificadorEvt><id>ID1</id><nrRec>1.1.1</nrRec></identificadorEvt>
        <identificadorEvt><id>ID2</id><nrRec>1.1.2</nrRec></identificadorEvt>
      </identificadoresEvts>
    </retornoIdentificadoresEvts>
  </retornoConsultaIdentificadoresEvts>
</eSocial>"""

RESP_DOWNLOAD = b"""<?xml version="1.0"?>
<eSocial>
  <retornoDownload>
    <arquivo>
      <id>ID1</id>
      <nrRec>1.1.1</nrRec>
      <eSocial><evtInfoEmpregador Id="ID1"/></eSocial>
    </arquivo>
  </retornoDownload>
</eSocial>"""


def test_parse_identificadores():
    ret = parse_retorno_identificadores(RESP_IDENT)
    assert ret.qtde_total == 2
    assert len(ret.identificadores) == 2
    assert ret.identificadores[0].id_evento == "ID1"


def test_parse_download():
    itens = parse_retorno_download(RESP_DOWNLOAD)
    assert len(itens) == 1
    assert itens[0].id_evento == "ID1"
    assert b"evtInfoEmpregador" in itens[0].xml_evento


def test_download_limite(certificado_teste, ide_transmissor, ide_empregador):
    cliente = ESocialClient(
        certificado_teste,
        Ambiente.PRODUCAO_RESTRITA,
        ide_transmissor,
        validar_xsd=False,
    )
    dl = cliente.download(ide_empregador)
    with pytest.raises(ESocialQuantidadeEventosExcedidaError):
        dl.baixar_por_id([])
    with pytest.raises(ESocialQuantidadeEventosExcedidaError):
        dl.baixar_por_id([f"ID{i}" for i in range(51)])


def test_fluxo_consulta_e_download_mock(certificado_teste, ide_transmissor, ide_empregador):
    cliente = ESocialClient(
        certificado_teste,
        Ambiente.PRODUCAO_RESTRITA,
        ide_transmissor,
        validar_xsd=False,
    )
    urls = BASE_URLS[Ambiente.PRODUCAO_RESTRITA]
    dl = cliente.download(ide_empregador)
    with requests_mock.Mocker() as m:
        m.post(urls["consultar_identificadores"], status_code=200, content=RESP_IDENT)
        m.post(urls["solicitar_download"], status_code=200, content=RESP_DOWNLOAD)
        ret = dl.consultar_identificadores_empregador("S-1000", "2026-01")
        assert len(ret.identificadores) == 2
        baixados = dl.baixar_apos_consulta(ret)
        assert len(baixados) == 1
