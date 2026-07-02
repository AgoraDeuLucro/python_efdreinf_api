from py_reinf.config import Ambiente
from py_reinf.envelope import IdeContribuinte, IdeEvento
from py_reinf.eventos.r1000 import EventoR1000


def test_campos_opcionais_omitidos():
    evento = EventoR1000(
        ide_evento=IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="1.0"),
        ide_contri=IdeContribuinte(tp_insc=1, nr_insc="12345678"),
    )
    xml = evento.serializar().decode()
    assert "classTrib" not in xml
    assert "tpAmb" in xml
    assert "\n  " not in xml  # sem pretty print
