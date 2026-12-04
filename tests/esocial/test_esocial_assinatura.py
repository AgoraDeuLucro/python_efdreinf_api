from py_reinf.assinatura import assinar_evento_xml, verificar_assinatura
from py_reinf.xml_utils import serializar_xml


def test_assinar_evento_esocial(certificado_teste, evento_s1000):
    xml = evento_s1000.montar_xml()
    assinado = assinar_evento_xml(xml, certificado_teste)
    bruto = serializar_xml(assinado)
    assert b"Signature" in bruto
    assert verificar_assinatura(bruto, certificado_teste.cert_pem)


def test_assinatura_contem_signature(certificado_teste, evento_s1000):
    xml = evento_s1000.montar_xml()
    assinado = assinar_evento_xml(xml, certificado_teste)
    assert assinado.find(".//{http://www.w3.org/2000/09/xmldsig#}Signature") is not None
