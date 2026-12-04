import pytest

from py_reinf.config import Ambiente
from py_reinf.esocial.config import ENV_ALLOW_PRODUCAO_RESTRITA
from py_reinf.esocial.envelope import IdeEmpregador, IdeEvento
from py_reinf.esocial.eventos.s1000 import EventoS1000, IdePeriodo, Inclusao, InfoCadastro


@pytest.fixture(autouse=True)
def allow_producao_restrita_nos_testes(monkeypatch):
    """Habilita PRODUCAO_RESTRITA apenas nos testes (sem transmissao real)."""
    monkeypatch.setenv(ENV_ALLOW_PRODUCAO_RESTRITA, "1")


@pytest.fixture
def ide_empregador():
    return IdeEmpregador(tp_insc=1, nr_insc="12345678")


@pytest.fixture
def ide_transmissor():
    return IdeEmpregador(tp_insc=1, nr_insc="12345678000199")


@pytest.fixture
def ide_evento_restrita():
    return IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="pytest")


@pytest.fixture
def evento_s1000(ide_evento_restrita, ide_empregador):
    return EventoS1000(
        ide_evento=ide_evento_restrita,
        ide_empregador=ide_empregador,
        operacao=Inclusao(
            ide_periodo=IdePeriodo(ini_valid="2026-01"),
            info_cadastro=InfoCadastro(class_trib="01"),
        ),
    )
