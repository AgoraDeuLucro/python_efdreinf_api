from py_reinf.esocial.parsers import parse_totalizadores, parse_protocolo_envio
from py_reinf.esocial.exceptions import ESocialLoteRejeitadoNivel1Error
import pytest


def test_parse_totalizadores_tags_tot():
    xml = b"""<?xml version="1.0"?>
    <eSocial>
      <tot tipo="S-5001"><cpfTrab>12345678901</cpfTrab></tot>
      <tot tipo="S-5011"><nrRecibo>1.1.1</nrRecibo></tot>
      <tot tipo="S-5002"><cpfTrab>999</cpfTrab></tot>
      <tot tipo="S-5003"><cpfTrab>888</cpfTrab></tot>
      <tot tipo="S-5012"/>
      <tot tipo="S-5013"/>
    </eSocial>"""
    tots = parse_totalizadores(xml)
    tipos = {t.tipo for t in tots}
    assert tipos == {"S-5001", "S-5002", "S-5003", "S-5011", "S-5012", "S-5013"}


def test_lote_rejeitado_nivel1():
    xml = b"""<eSocial><status><cdResposta>401</cdResposta>
      <descResposta>rejeitado</descResposta></status></eSocial>"""
    with pytest.raises(ESocialLoteRejeitadoNivel1Error):
        parse_protocolo_envio(xml)
