from lxml import etree
from signxml import XMLSigner, XMLVerifier
from signxml.algorithms import (
    CanonicalizationMethod,
    DigestAlgorithm,
    SignatureMethod,
)

from .certificado import CertificadoA1
from .exceptions import AssinaturaError


def assinar_evento_xml(xml_element: etree._Element, certificado: CertificadoA1) -> etree._Element:
    """Assina o evento com XML-DSig enveloped (RSA-SHA256, C14N classico, EndCertOnly).

    Args:
        xml_element: Elemento XML raiz do evento a assinar.
        certificado: Certificado A1 com chave e certificado PEM.

    Returns:
        Elemento XML com a assinatura enveloped anexada.

    Raises:
        AssinaturaError: Se a assinatura falhar.

    Documentação:
        Manual eSocial v1.16 §6.7; Manual EFD-Reinf secao 3.2.
        EndCertOnly: passa somente o certificado do usuario final (sem cadeia).

    IMPORTANTE sobre o namespace da assinatura: o manual (secao 3.2) exibe a tag
    `<Signature>` com namespace default (`xmlns="http://www.w3.org/2000/09/xmldsig#"`,
    sem prefixo). O `signxml` emite `<ds:Signature ...>`. Reescrever o prefixo `ds:` para
    namespace default APOS a assinatura invalida criptograficamente a assinatura, porque a
    Canonical XML (C14N) do `SignedInfo` -- sobre a qual o `SignatureValue` e calculado --
    inclui os prefixos de namespace. Como o prefixo e semanticamente irrelevante em XML e
    em XML-DSig, mantem-se a saida valida do `signxml` (com prefixo `ds`) em vez de produzir
    uma assinatura invalida apenas para casar cosmeticamente com o exemplo do manual.
    """
    signer = XMLSigner(
        signature_algorithm=SignatureMethod.RSA_SHA256,
        digest_algorithm=DigestAlgorithm.SHA256,
        c14n_algorithm=CanonicalizationMethod.CANONICAL_XML_1_0,
    )
    try:
        return signer.sign(
            xml_element, key=certificado.key_pem, cert=certificado.cert_pem
        )
    except Exception as exc:
        raise AssinaturaError(f"Falha ao assinar evento: {exc}") from exc


def verificar_assinatura(xml_bytes: bytes, cert_pem: bytes) -> bool:
    """Verifica a assinatura XML-DSig de um documento.

    Args:
        xml_bytes: Documento XML assinado em bytes.
        cert_pem: Certificado PEM esperado do assinante.

    Returns:
        ``True`` se a assinatura for valida; ``False`` caso contrario.

    Documentação:
        Manual eSocial v1.16 §6.8; Manual EFD-Reinf secao de verificacao de assinatura.
    """
    try:
        XMLVerifier().verify(xml_bytes, x509_cert=cert_pem)
        return True
    except Exception:
        return False
