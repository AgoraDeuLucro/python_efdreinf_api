import pytest

from py_reinf.config import Ambiente
from py_reinf.esocial.envelope import IdeEmpregador, IdeEvento
from py_reinf.esocial.eventos.s1000 import EventoS1000, IdePeriodo, Inclusao, InfoCadastro
from py_reinf.esocial.eventos.s2200 import EventoS2200, Trabalhador, Vinculo
from py_reinf.esocial.exceptions import (
    ESocialPrecedenciaError,
    ESocialQuantidadeEventosExcedidaError,
)
from py_reinf.esocial.lote import LoteBuilder
from py_reinf.assinatura import assinar_evento_xml


def _s1000(n=0):
    return EventoS1000(
        ide_evento=IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="t"),
        ide_empregador=IdeEmpregador(tp_insc=1, nr_insc="12345678"),
        operacao=Inclusao(
            ide_periodo=IdePeriodo(ini_valid="2026-01"),
            info_cadastro=InfoCadastro(class_trib="01"),
        ),
        id_evento=f"ID11234567800000020260101120000{n:05d}",
    )


def test_lote_excede_50(certificado_teste):
    eventos = [_s1000(i) for i in range(51)]
    with pytest.raises(ESocialQuantidadeEventosExcedidaError):
        LoteBuilder(
            eventos,
            ide_empregador=IdeEmpregador(1, "12345678"),
            ide_transmissor=IdeEmpregador(1, "12345678000199"),
        )


def test_lote_grupo_misto():
    s1000 = _s1000(1)
    s2200 = EventoS2200(
        ide_evento=IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="t"),
        ide_empregador=IdeEmpregador(tp_insc=1, nr_insc="12345678"),
        trabalhador=Trabalhador(
            cpf_trab="12345678901",
            nm_trab="Teste",
            sexo="M",
            raca_cor=1,
            grau_instr="01",
            dt_nascto="1990-01-01",
        ),
        vinculo=Vinculo(tp_reg_trab=1, tp_reg_prev=1, dt_adm="2026-01-01", cod_categ=101),
        id_evento="ID1123456780000002026010112000000002",
    )
    with pytest.raises(ESocialPrecedenciaError):
        LoteBuilder(
            [s1000, s2200],
            ide_empregador=IdeEmpregador(1, "12345678"),
            ide_transmissor=IdeEmpregador(1, "12345678000199"),
        )


def test_construir_lote_assinado(certificado_teste):
    builder = LoteBuilder(
        [_s1000(1)],
        ide_empregador=IdeEmpregador(1, "12345678"),
        ide_transmissor=IdeEmpregador(1, "12345678000199"),
    )
    xml = builder.construir_xml_assinado(
        lambda el: assinar_evento_xml(el, certificado_teste)
    )
    assert b"envioLoteEventos" in xml
    assert b"Signature" in xml
    assert b'grupo="1"' in xml
