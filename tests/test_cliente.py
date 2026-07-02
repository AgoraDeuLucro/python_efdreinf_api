import pytest
import requests_mock

from py_reinf.certificado import CertificadoA1
from py_reinf.cliente import ReinfClient
from py_reinf.config import Ambiente
from py_reinf.envelope import IdeContribuinte, IdeEvento
from py_reinf.eventos.r1000 import EventoR1000
from py_reinf.exceptions import AmbienteInconsistenteError
from py_reinf.lote import CdRespostaLote

RECEPCAO = "https://pre-reinf.receita.economia.gov.br/recepcao/lotes"
CONSULTA_LOTE = "https://pre-reinf.receita.economia.gov.br/consulta/lotes/{p}"
CONSULTA_RECIBO = "https://pre-reinf.receita.economia.gov.br/consulta/reciboevento"


def _cliente(certificado_teste, retry=None):
    return ReinfClient(
        certificado=certificado_teste,
        ambiente=Ambiente.PRODUCAO_RESTRITA,
        retry_config=retry,
    )


def _evento(ambiente=Ambiente.PRODUCAO_RESTRITA):
    return EventoR1000(
        ide_evento=IdeEvento(tp_amb=ambiente, proc_emi=1, ver_proc="1.0"),
        ide_contri=IdeContribuinte(tp_insc=1, nr_insc="12345678000199"),
    )


def test_montar_lote_gera_xml_assinado(certificado_teste: CertificadoA1):
    cliente = _cliente(certificado_teste)
    xml = cliente.montar_lote([_evento()])
    assert xml.startswith(b"<?xml")
    assert b"loteEventos" in xml
    assert b"Signature" in xml


def test_montar_lote_ambiente_inconsistente(certificado_teste: CertificadoA1):
    cliente = _cliente(certificado_teste)
    with pytest.raises(AmbienteInconsistenteError):
        cliente.montar_lote([_evento(ambiente=Ambiente.PRODUCAO)])


def test_montar_lote_chama_validador_xsd(certificado_teste: CertificadoA1):
    chamado = {}

    def validador(xml_bytes):
        chamado["xml"] = xml_bytes

    cliente = ReinfClient(
        certificado=certificado_teste,
        ambiente=Ambiente.PRODUCAO_RESTRITA,
        validador_xsd=validador,
    )
    cliente.montar_lote([_evento()])
    assert "xml" in chamado


def test_enviar_lote_retorna_protocolo(certificado_teste: CertificadoA1):
    cliente = _cliente(certificado_teste)
    resposta = b"<retorno><protocoloEnvio>P-123</protocoloEnvio><cdResposta>1</cdResposta></retorno>"
    with requests_mock.Mocker() as m:
        m.post(RECEPCAO, status_code=201, content=resposta)
        protocolo = cliente.enviar_lote(b"<lote/>")
    assert protocolo.numero_protocolo == "P-123"
    assert protocolo.cd_resposta == CdRespostaLote.EM_PROCESSAMENTO


def test_consultar_lote(certificado_teste: CertificadoA1):
    cliente = _cliente(certificado_teste)
    resposta = b"""<retorno><numeroProtocolo>P-123</numeroProtocolo>
        <cdResposta>2</cdResposta>
        <evento Id="ID1123456780001992024010112000000001"><nrRecibo>R-1</nrRecibo></evento>
    </retorno>"""
    with requests_mock.Mocker() as m:
        m.get(CONSULTA_LOTE.format(p="P-123"), status_code=200, content=resposta)
        retorno = cliente.consultar_lote("P-123")
    assert retorno.cd_resposta == CdRespostaLote.PROCESSADO_SUCESSO
    assert retorno.eventos[0].nr_recibo == "R-1"


def test_aguardar_processamento_faz_polling(certificado_teste: CertificadoA1):
    cliente = _cliente(certificado_teste)
    em_proc = b"<retorno><numeroProtocolo>P</numeroProtocolo><cdResposta>1</cdResposta></retorno>"
    concluido = b"<retorno><numeroProtocolo>P</numeroProtocolo><cdResposta>2</cdResposta></retorno>"
    with requests_mock.Mocker() as m:
        m.get(
            CONSULTA_LOTE.format(p="P"),
            [
                {"status_code": 200, "content": em_proc},
                {"status_code": 200, "content": concluido},
            ],
        )
        retorno = cliente.aguardar_processamento("P", intervalo_s=0, timeout_s=5)
    assert retorno.cd_resposta == CdRespostaLote.PROCESSADO_SUCESSO


def test_aguardar_processamento_respeita_timeout(certificado_teste: CertificadoA1):
    cliente = _cliente(certificado_teste)
    em_proc = b"<retorno><numeroProtocolo>P</numeroProtocolo><cdResposta>1</cdResposta></retorno>"
    with requests_mock.Mocker() as m:
        m.get(CONSULTA_LOTE.format(p="P"), status_code=200, content=em_proc)
        retorno = cliente.aguardar_processamento("P", intervalo_s=0, timeout_s=-1)
    assert retorno.cd_resposta == CdRespostaLote.EM_PROCESSAMENTO


def test_consultar_recibo_r1000(certificado_teste: CertificadoA1):
    cliente = _cliente(certificado_teste)
    resposta = b"""<retorno><ideContri>
        <iniValid>2024-01</iniValid><fimValid>2024-12</fimValid>
    </ideContri></retorno>"""
    with requests_mock.Mocker() as m:
        m.get(
            CONSULTA_RECIBO + "/R1000/1/12345678",
            status_code=200,
            content=resposta,
        )
        recibos = cliente.consultar_recibo_r1000(tp_insc=1, nr_insc="12345678")
    assert len(recibos) == 1
    assert recibos[0].ini_valid == "2024-01"
    assert recibos[0].fim_valid == "2024-12"


def test_consultar_recibo_404_retorna_lista_vazia(certificado_teste: CertificadoA1):
    cliente = _cliente(certificado_teste)
    with requests_mock.Mocker() as m:
        m.get(CONSULTA_RECIBO + "/R1000/1/12345678", status_code=404, content=b"")
        recibos = cliente.consultar_recibo_r1000(tp_insc=1, nr_insc="12345678")
    assert recibos == []


def test_consultar_recibo_per_apur_invalido(certificado_teste: CertificadoA1):
    cliente = _cliente(certificado_teste)
    with pytest.raises(ValueError):
        cliente.consultar_recibo_r2098(
            tp_insc=1, nr_insc="12345678", per_apur="2024/01"
        )


def test_limpar_base_apenas_em_producao_restrita(certificado_teste: CertificadoA1):
    cliente = ReinfClient(
        certificado=certificado_teste, ambiente=Ambiente.PRODUCAO
    )
    with pytest.raises(AmbienteInconsistenteError):
        cliente.limpar_base_producao_restrita(tp_insc=1, nr_insc="12345678000199")
