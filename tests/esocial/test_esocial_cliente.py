import os

import pytest
import requests_mock

from py_reinf.config import Ambiente
from py_reinf.esocial.cliente import ESocialClient
from py_reinf.esocial.config import BASE_URLS, ENV_ALLOW_PRODUCAO
from py_reinf.esocial.exceptions import ESocialProducaoBloqueadaError
from py_reinf.esocial.envelope import IdeEmpregador
from py_reinf.exceptions import AmbienteInconsistenteError
from py_reinf.esocial.envelope import IdeEvento
from py_reinf.esocial.eventos.s1000 import EventoS1000, IdePeriodo, Inclusao, InfoCadastro


def _cliente(certificado_teste, ide_transmissor):
    return ESocialClient(
        certificado=certificado_teste,
        ambiente=Ambiente.PRODUCAO_RESTRITA,
        ide_transmissor=ide_transmissor,
        validar_xsd=False,
    )


def test_guard_producao_sem_env(certificado_teste, ide_transmissor, monkeypatch):
    monkeypatch.delenv(ENV_ALLOW_PRODUCAO, raising=False)
    with pytest.raises(ESocialProducaoBloqueadaError):
        ESocialClient(
            certificado=certificado_teste,
            ambiente=Ambiente.PRODUCAO,
            ide_transmissor=ide_transmissor,
        )


def test_guard_producao_com_env(certificado_teste, ide_transmissor, monkeypatch):
    monkeypatch.setenv(ENV_ALLOW_PRODUCAO, "1")
    cliente = ESocialClient(
        certificado=certificado_teste,
        ambiente=Ambiente.PRODUCAO,
        ide_transmissor=ide_transmissor,
        validar_xsd=False,
    )
    assert cliente.ambiente == Ambiente.PRODUCAO


def test_montar_lote(certificado_teste, ide_transmissor, evento_s1000):
    cliente = _cliente(certificado_teste, ide_transmissor)
    xml = cliente.montar_lote([evento_s1000])
    assert b"envioLoteEventos" in xml
    assert b"Signature" in xml


def test_ambiente_inconsistente(certificado_teste, ide_transmissor, ide_empregador):
    cliente = _cliente(certificado_teste, ide_transmissor)
    evt = EventoS1000(
        ide_evento=IdeEvento(tp_amb=Ambiente.PRODUCAO, proc_emi=1, ver_proc="t"),
        ide_empregador=ide_empregador,
        operacao=Inclusao(
            ide_periodo=IdePeriodo(ini_valid="2026-01"),
            info_cadastro=InfoCadastro(class_trib="01"),
        ),
    )
    with pytest.raises(AmbienteInconsistenteError):
        cliente.montar_lote([evt])


def test_enviar_e_consultar_mock(certificado_teste, ide_transmissor, evento_s1000):
    cliente = _cliente(certificado_teste, ide_transmissor)
    urls = BASE_URLS[Ambiente.PRODUCAO_RESTRITA]
    resp_envio = b"""<?xml version="1.0"?>
    <eSocial>
      <retornoEnvioLoteEventos>
        <status><cdResposta>201</cdResposta><descResposta>ok</descResposta></status>
        <dadosRecepcaoLote><protocoloEnvio>1.1.20260101</protocoloEnvio></dadosRecepcaoLote>
      </retornoEnvioLoteEventos>
    </eSocial>"""
    resp_consulta = b"""<?xml version="1.0"?>
    <eSocial>
      <retornoProcessamentoLoteEventos>
        <status><cdResposta>201</cdResposta><descResposta>ok</descResposta></status>
        <dadosRecepcaoLote><protocoloEnvio>1.1.20260101</protocoloEnvio></dadosRecepcaoLote>
        <retornoEvento Id="ID1">
          <nrRecibo>1.1.0000000000000000001</nrRecibo>
          <cdResposta>201</cdResposta>
        </retornoEvento>
      </retornoProcessamentoLoteEventos>
    </eSocial>"""
    with requests_mock.Mocker() as m:
        m.post(urls["enviar_lote"], status_code=200, content=resp_envio)
        m.post(urls["consultar_lote"], status_code=200, content=resp_consulta)
        xml = cliente.montar_lote([evento_s1000])
        protocolo = cliente.enviar_lote(xml)
        assert protocolo.numero_protocolo == "1.1.20260101"
        retorno = cliente.consultar_lote(protocolo.numero_protocolo)
        assert retorno.cd_resposta == 201
