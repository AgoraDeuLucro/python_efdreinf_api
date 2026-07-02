from py_reinf.config import Ambiente
from py_reinf.envelope import IdeContribuinte, IdeEvento
from py_reinf.eventos.categorias import EventoCategoria
from py_reinf.eventos.r1000 import EventoR1000
from py_reinf.eventos.r2099 import EventoR2099
from py_reinf.exceptions import FechamentoEmLoteMistoError, QuantidadeEventosExcedidaError
from py_reinf.lote import LoteBuilder


def _evento_r1000():
    return EventoR1000(
        ide_evento=IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="1.0"),
        ide_contri=IdeContribuinte(tp_insc=1, nr_insc="12345678"),
    )


def test_lote_mais_de_50_eventos():
    eventos = [_evento_r1000() for _ in range(51)]
    try:
        LoteBuilder(eventos)
        assert False, "deveria levantar excecao"
    except QuantidadeEventosExcedidaError:
        pass


def test_fechamento_em_lote_misto():
    evt_fech = EventoR2099(
        ide_evento=IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="1.0"),
        ide_contri=IdeContribuinte(tp_insc=1, nr_insc="12345678"),
    )
    try:
        LoteBuilder([_evento_r1000(), evt_fech])
        assert False
    except FechamentoEmLoteMistoError:
        pass
