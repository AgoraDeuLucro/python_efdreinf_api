from lxml import etree
from signxml import XMLSigner, XMLVerifier
from signxml.algorithms import (
    CanonicalizationMethod,
    DigestAlgorithm,
    SignatureMethod,
)

from .certificado import CertificadoA1
from .config import NAMESPACE_XMLDSIG
from .exceptions import AssinaturaError


def assinar_evento_xml(xml_element: etree._Element, certificado: CertificadoA1) -> etree._Element:
    signer = XMLSigner(
        signature_algorithm=SignatureMethod.RSA_SHA256,
        digest_algorithm=DigestAlgorithm.SHA256,
        c14n_algorithm=CanonicalizationMethod.CANONICAL_XML_1_0,
    )
    try:
        assinado = signer.sign(
            xml_element, key=certificado.key_pem, cert=certificado.cert_pem
        )
        return _ajustar_namespace_assinatura(assinado)
    except Exception as exc:
        raise AssinaturaError(f"Falha ao assinar evento: {exc}") from exc


def verificar_assinatura(xml_bytes: bytes, cert_pem: bytes) -> bool:
    try:
        XMLVerifier().verify(xml_bytes, x509_cert=cert_pem)
        return True
    except Exception:
        return False


def _ajustar_namespace_assinatura(xml_element: etree._Element) -> etree._Element:
    """Garante Signature com namespace default conforme manual secao 3.2."""
    ns_ds = NAMESPACE_XMLDSIG
    for elem in xml_element.iter():
        if elem.tag.endswith("Signature") or elem.tag == f"{{{ns_ds}}}Signature":
            if elem.tag != "Signature":
                elem.tag = "Signature"
            elem.nsmap.clear()
            elem.set("xmlns", ns_ds)
            for child in elem.iter():
                if child is elem:
                    continue
                if child.tag.startswith(f"{{{ns_ds}}}"):
                    child.tag = child.tag.split("}", 1)[1]
    return xml_element
