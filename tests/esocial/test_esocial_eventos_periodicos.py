from py_reinf.config import Ambiente
from py_reinf.esocial.envelope import IdeEmpregador, IdeEvento
from py_reinf.esocial.eventos.s1200 import EventoS1200, DmDev, ItensRemun
from py_reinf.esocial.eventos.s1210 import EventoS1210, InfoPgto
from py_reinf.esocial.eventos.s1299 import EventoS1299, InfoFech
from py_reinf.esocial.eventos.s3000 import EventoS3000, InfoExclusao
from py_reinf.esocial.eventos.categorias import GrupoLote


def _base(per_apur=None):
    return IdeEvento(
        tp_amb=Ambiente.PRODUCAO_RESTRITA,
        proc_emi=1,
        ver_proc="t",
        per_apur=per_apur,
    ), IdeEmpregador(1, "12345678")


def test_s1200_s1210():
    ide_e, ide_emp = _base("2026-01")
    s1200 = EventoS1200(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        cpf_trab="12345678901",
        dm_devs=[
            DmDev(
                ide_dm_dev="1",
                cod_categ=101,
                itens_remun=[ItensRemun("R1", "T1", "1000,00")],
            )
        ],
    )
    s1210 = EventoS1210(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        cpf_benef="12345678901",
        info_pgtos=[InfoPgto(dt_pgto="2026-01-31", tp_pgto=1, vr_liq="1000,00")],
    )
    assert b"evtRemun" in s1200.serializar()
    assert b"infoPgto" in s1210.serializar()


def test_s1299_sem_movimento():
    ide_e, ide_emp = _base("2026-01")
    evt = EventoS1299.sem_movimento(ide_e, ide_emp, comp_sem_mov_to="2026-01")
    xml = evt.serializar()
    assert b"<evtRemun>N</evtRemun>" in xml
    assert b"compSemMovto>2026-01" in xml


def test_s3000_grupo_conforme_evento_excluido():
    ide_e, ide_emp = _base()
    exclusao_tab = EventoS3000(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        info_exclusao=InfoExclusao(tp_evento="S-1000", nr_rec_evt="1.1.1"),
    )
    exclusao_per = EventoS3000(
        ide_evento=ide_e,
        ide_empregador=ide_emp,
        info_exclusao=InfoExclusao(tp_evento="S-1200", nr_rec_evt="1.1.2"),
    )
    assert exclusao_tab.grupo_lote == int(GrupoLote.TABELAS)
    assert exclusao_per.grupo_lote == int(GrupoLote.PERIODICOS)
    assert b"tpEvento>S-1000" in exclusao_tab.serializar()
