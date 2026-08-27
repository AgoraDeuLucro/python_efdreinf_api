from lxml import etree

from decimal import Decimal

from py_reinf.config import Ambiente
from py_reinf.envelope import IdeContribuinte, IdeEvento
from py_reinf.eventos import REGISTRY
from py_reinf.eventos.r1000 import (
    Contato,
    EventoR1000,
    IdePeriodo,
    Inclusao,
    InfoCadastro,
)
from py_reinf.eventos.r4020 import (
    EventoR4020,
    IdeBenef,
    IdeEstab,
    IdePgto,
    InfoPgto,
    Retencoes,
)
from py_reinf.eventos.r9000 import EventoR9000, InfoExclusao


def _ide_evento():
    return IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="1.0")


def _ide_contri():
    return IdeContribuinte(tp_insc=1, nr_insc="12345678000199")


def _achar(raiz, tag: str):
    encontrados = raiz.xpath(f".//*[local-name()='{tag}']")
    return encontrados[0] if encontrados else None


def test_todos_eventos_do_registry_serializam():
    assert len(REGISTRY) == 19
    for codigo, classe in REGISTRY.items():
        evento = classe(ide_evento=_ide_evento(), ide_contri=_ide_contri())
        xml = evento.serializar()
        raiz = etree.fromstring(xml)
        assert etree.QName(raiz).localname == "Reinf", f"{codigo}: raiz inesperada {raiz.tag}"
        evt = _achar(raiz, classe.tag_evento)
        assert evt is not None, f"{codigo}: tag_evento {classe.tag_evento} ausente"
        assert evt.get("id") == evento.id_evento


def test_namespace_por_versao_e_nome_evento():
    evento = EventoR1000(ide_evento=_ide_evento(), ide_contri=_ide_contri())
    raiz = evento.montar_xml()
    ns = raiz.nsmap[None]
    assert ns.endswith("/evtInfoContribuinte/v2_01_02")


def test_ordem_dos_campos_ide_evento():
    evento = EventoR1000(
        ide_evento=IdeEvento(
            tp_amb=Ambiente.PRODUCAO_RESTRITA,
            proc_emi=1,
            ver_proc="1.0",
            ind_retif=1,
            per_apur="2024-01",
        ),
        ide_contri=_ide_contri(),
    )
    raiz = evento.montar_xml()
    ide_evento = _achar(raiz, "ideEvento")
    tags = [etree.QName(filho).localname for filho in ide_evento]
    assert tags == ["indRetif", "perApur", "tpAmb", "procEmi", "verProc"]


def test_id_evento_reutilizado_no_atributo():
    evento = EventoR1000(ide_evento=_ide_evento(), ide_contri=_ide_contri())
    raiz = evento.montar_xml()
    evt = _achar(raiz, "evtInfoContri")
    assert evt.get("id") == evento.id_evento
    assert evento.id_evento.startswith("ID1")
    assert len(evento.id_evento) == 36


def test_id_evento_explicito_preservado():
    id_fixo = "ID1123456780001992024010112000000001"
    evento = EventoR1000(
        ide_evento=_ide_evento(), ide_contri=_ide_contri(), id_evento=id_fixo
    )
    assert evento.id_evento == id_fixo
    raiz = evento.montar_xml()
    assert _achar(raiz, "evtInfoContri").get("id") == id_fixo


def test_r1000_inclusao_conteudo_completo():
    evento = EventoR1000(
        ide_evento=_ide_evento(),
        ide_contri=_ide_contri(),
        operacao=Inclusao(
            ide_periodo=IdePeriodo(ini_valid="2024-01"),
            info_cadastro=InfoCadastro(
                class_trib="01",
                ind_escrituracao=0,
                ind_desoneracao=0,
                ind_acordo_isen_multa=0,
                contato=Contato(nm_ctt="Fulano", cpf_ctt="12345678901"),
            ),
        ),
    )
    xml = evento.serializar().decode()
    assert "<inclusao>" in xml
    assert "<classTrib>01</classTrib>" in xml
    assert "<nmCtt>Fulano</nmCtt>" in xml
    assert "<iniValid>2024-01</iniValid>" in xml


def test_campos_none_sao_omitidos():
    evento = EventoR1000(ide_evento=_ide_evento(), ide_contri=_ide_contri())
    xml = evento.serializar().decode()
    assert "indRetif" not in xml
    assert "perApur" not in xml
    assert "fimValid" not in xml


def test_r9000_info_exclusao():
    evento = EventoR9000(
        ide_evento=_ide_evento(),
        ide_contri=_ide_contri(),
        info_exclusao=InfoExclusao(
            tp_evento="R-2010", nr_rec_evt="1.2.3", per_apur="2024-01"
        ),
    )
    xml = evento.serializar().decode()
    assert "<tpEvento>R-2010</tpEvento>" in xml
    assert "<nrRecEvt>1.2.3</nrRecEvt>" in xml
    assert "<perApur>2024-01</perApur>" in xml


def test_serializacao_sem_pretty_print_e_sem_declaracao():
    evento = EventoR1000(ide_evento=_ide_evento(), ide_contri=_ide_contri())
    xml = evento.serializar()
    assert not xml.startswith(b"<?xml")
    assert b"\n  " not in xml


def test_r4020_info_pgto_retencoes_com_virgula():
    evento = EventoR4020(
        ide_evento=IdeEvento(
            tp_amb=Ambiente.PRODUCAO_RESTRITA,
            proc_emi=1,
            ver_proc="1.0",
            ind_retif=1,
            per_apur="2024-01",
        ),
        ide_contri=_ide_contri(),
        ide_estab=IdeEstab(
            tp_insc_estab=1,
            nr_insc_estab="12345678000199",
            ide_benef=IdeBenef(
                cnpj_benef="98765432000111",
                ide_pgto=[
                    IdePgto(
                        nat_rend="12001",
                        info_pgto=[
                            InfoPgto(
                                dt_fg="2024-01-15",
                                vlr_bruto=1500.5,
                                retencoes=Retencoes(
                                    vlr_base_ir="1500.50",
                                    vlr_ir=22.5,
                                    vlr_base_agreg=Decimal("1500.50"),
                                    vlr_agreg="69,75",
                                    vlr_csll=15,
                                    vlr_cofins="45.00",
                                    vlr_pp="9,75",
                                ),
                            )
                        ],
                    )
                ],
            ),
        ),
    )
    raiz = evento.montar_xml()
    assert _achar(raiz, "vlrRendBruto") is None
    assert _achar(raiz, "infoIR") is None
    assert _achar(raiz, "infoAgRet") is None

    assert _achar(raiz, "vlrBruto").text == "1500,50"
    ret = _achar(raiz, "retencoes")
    assert ret is not None
    assert _achar(ret, "vlrBaseIR").text == "1500,50"
    assert _achar(ret, "vlrIR").text == "22,50"
    assert _achar(ret, "vlrBaseAgreg").text == "1500,50"
    assert _achar(ret, "vlrAgreg").text == "69,75"
    assert _achar(ret, "vlrCSLL").text == "15,00"
    assert _achar(ret, "vlrCofins").text == "45,00"
    assert _achar(ret, "vlrPP").text == "9,75"
