import pytest

from py_reinf.config import Ambiente
from py_reinf.esocial.envelope import IdeEmpregador, IdeEvento
from py_reinf.esocial.eventos.s2200 import (
    EventoS2200,
    HorContratual,
    Trabalhador,
    Vinculo,
    TP_JORNADA_VALIDOS,
)
from py_reinf.esocial.eventos.s2206 import EventoS2206
from py_reinf.esocial.eventos.s2299 import EventoS2299, InfoDeslig
from py_reinf.esocial.eventos.s2300 import EventoS2300, InfoTSVInicio
from py_reinf.esocial.eventos.s2399 import EventoS2399, InfoTSVTermino


def _base():
    return (
        IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="t"),
        IdeEmpregador(1, "12345678"),
    )


def test_tp_jornada_nt_082026():
    assert {13, 14, 15, 16, 17, 18, 19}.issubset(TP_JORNADA_VALIDOS)


def test_s2200_tp_jornada_19():
    ide_e, ide_emp = _base()
    evt = EventoS2200(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        trabalhador=Trabalhador(
            cpf_trab="12345678901",
            nm_trab="Fulano",
            sexo="M",
            raca_cor=1,
            grau_instr="01",
            dt_nascto="1990-01-01",
        ),
        vinculo=Vinculo(
            tp_reg_trab=1,
            tp_reg_prev=1,
            dt_adm="2026-12-01",
            cod_categ=101,
            hor_contratual=HorContratual(tp_jornada=19, dsc_jorn="regime CCT"),
        ),
    )
    xml = evt.serializar()
    assert b"<tpJornada>19</tpJornada>" in xml


def test_s2200_tp_jornada_invalido():
    ide_e, ide_emp = _base()
    evt = EventoS2200(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        trabalhador=Trabalhador(
            cpf_trab="12345678901",
            nm_trab="Fulano",
            sexo="M",
            raca_cor=1,
            grau_instr="01",
            dt_nascto="1990-01-01",
        ),
        vinculo=Vinculo(
            tp_reg_trab=1,
            tp_reg_prev=1,
            dt_adm="2026-12-01",
            cod_categ=101,
            hor_contratual=HorContratual(tp_jornada=99),
        ),
    )
    with pytest.raises(ValueError):
        evt.serializar()


def test_s2206_s2299_s2300_s2399():
    ide_e, ide_emp = _base()
    s2206 = EventoS2206(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        cpf_trab="12345678901",
        matricula="A1",
        dt_alteracao="2026-12-01",
        cod_categ=101,
        hor_contratual=HorContratual(tp_jornada=13),
    )
    s2299 = EventoS2299(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        cpf_trab="12345678901",
        info_deslig=InfoDeslig(mtv_deslig="01", dt_deslig="2026-12-01"),
    )
    s2300 = EventoS2300(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        trabalhador=Trabalhador(
            cpf_trab="12345678901",
            nm_trab="Fulano",
            sexo="M",
            raca_cor=1,
            grau_instr="01",
            dt_nascto="1990-01-01",
        ),
        info_tsv_inicio=InfoTSVInicio(cod_categ=721, dt_inicio="2026-01-01"),
    )
    s2399 = EventoS2399(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        cpf_trab="12345678901",
        info_tsv_termino=InfoTSVTermino(dt_term="2026-12-01"),
    )
    assert b"tpJornada>13" in s2206.serializar()
    assert b"mtvDeslig" in s2299.serializar()
    assert b"infoTSVInicio" in s2300.serializar()
    assert b"dtTerm" in s2399.serializar()
