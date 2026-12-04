from py_reinf.esocial.eventos import REGISTRY
from py_reinf.esocial.eventos.s1000 import EventoS1000
from py_reinf.esocial.eventos.s1005 import EventoS1005, IdeEstab, DadosEstab, Inclusao as Inc1005
from py_reinf.esocial.eventos.s1000 import IdePeriodo, InfoCadastro, Inclusao
from py_reinf.esocial.eventos.s1010 import EventoS1010, IdeRubrica, DadosRubrica, Inclusao as Inc1010
from py_reinf.esocial.eventos.s1070 import EventoS1070, DadosProc, Inclusao as Inc1070
from py_reinf.esocial.envelope import IdeEmpregador, IdeEvento
from py_reinf.config import Ambiente


def _ide():
    return IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="t"), IdeEmpregador(1, "12345678")


def test_registry_tabelas():
    for cod in ("S-1000", "S-1005", "S-1010", "S-1070"):
        assert cod in REGISTRY


def test_serializar_s1000():
    ide_e, ide_emp = _ide()
    evt = EventoS1000(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        operacao=Inclusao(
            ide_periodo=IdePeriodo("2026-01"),
            info_cadastro=InfoCadastro(class_trib="01"),
        ),
    )
    xml = evt.serializar()
    assert b"evtInfoEmpregador" in xml
    assert b'Id="' in xml
    assert b"eSocial" in xml


def test_serializar_s1005_s1010_s1070():
    ide_e, ide_emp = _ide()
    e1005 = EventoS1005(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        operacao=Inc1005(
            ide_estab=IdeEstab(1, "12345678000199"),
            dados_estab=DadosEstab(cnae_prep="6201501"),
            ide_periodo=IdePeriodo("2026-01"),
        ),
    )
    e1010 = EventoS1010(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        operacao=Inc1010(
            ide_rubrica=IdeRubrica("R001", "TAB1"),
            dados_rubrica=DadosRubrica(dsc_rubr="Salario", nat_rubr=1000, tp_rubr=1),
            ide_periodo=IdePeriodo("2026-01"),
        ),
    )
    e1070 = EventoS1070(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        operacao=Inc1070(
            tp_proc=1,
            nr_proc="12345678901234567890",
            ide_periodo=IdePeriodo("2026-01"),
            dados_proc=DadosProc(ind_autoria=1, ind_mat_proc=1),
        ),
    )
    assert b"evtTabEstab" in e1005.serializar()
    assert b"evtTabRubrica" in e1010.serializar()
    assert b"evtTabProcesso" in e1070.serializar()
