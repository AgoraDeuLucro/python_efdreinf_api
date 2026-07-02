from lxml import etree

from py_reinf.assinatura import assinar_evento_xml, verificar_assinatura
from py_reinf.certificado import CertificadoA1
from py_reinf.config import Ambiente, NAMESPACE_XMLDSIG
from py_reinf.envelope import IdeContribuinte, IdeEvento
from py_reinf.eventos.r1000 import EventoR1000
from py_reinf.xml_utils import serializar_xml


def _evento():
    return EventoR1000(
        ide_evento=IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="1.0"),
        ide_contri=IdeContribuinte(tp_insc=1, nr_insc="12345678000199"),
    )


def test_assinatura_adiciona_signature(certificado_teste: CertificadoA1):
    xml = _evento().montar_xml()
    assinado = assinar_evento_xml(xml, certificado_teste)
    signatures = [
        el for el in assinado.iter() if etree.QName(el).localname == "Signature"
    ]
    assert len(signatures) == 1


def test_signature_declara_namespace_xmldsig(certificado_teste: CertificadoA1):
    xml = _evento().montar_xml()
    assinado = assinar_evento_xml(xml, certificado_teste)
    xml_bytes = serializar_xml(assinado)
    assert NAMESPACE_XMLDSIG.encode() in xml_bytes
    signatures = [
        el for el in assinado.iter() if etree.QName(el).localname == "Signature"
    ]
    assert signatures[0].tag == f"{{{NAMESPACE_XMLDSIG}}}Signature"


def test_round_trip_assinatura_valida(certificado_teste: CertificadoA1):
    xml = _evento().montar_xml()
    assinado = assinar_evento_xml(xml, certificado_teste)
    xml_bytes = serializar_xml(assinado)
    assert verificar_assinatura(xml_bytes, certificado_teste.cert_pem) is True


def test_verificacao_falha_com_xml_adulterado(certificado_teste: CertificadoA1):
    xml = _evento().montar_xml()
    assinado = assinar_evento_xml(xml, certificado_teste)
    xml_bytes = serializar_xml(assinado).replace(b"12345678000199", b"99999999000199")
    assert verificar_assinatura(xml_bytes, certificado_teste.cert_pem) is False
