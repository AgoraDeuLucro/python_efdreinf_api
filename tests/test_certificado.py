import datetime

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives.serialization import BestAvailableEncryption, pkcs12
from cryptography.x509.oid import NameOID

from py_reinf.certificado import CertificadoA1
from py_reinf.exceptions import CertificadoError, CertificadoExpiradoError


def _gerar_pfx(not_before, not_after, senha=b"test", com_cnpj=False):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    atributos = [x509.NameAttribute(NameOID.COMMON_NAME, "Teste EFD-Reinf")]
    if com_cnpj:
        atributos.append(
            x509.NameAttribute(
                x509.ObjectIdentifier("2.16.76.1.3.3"), "33390170000189"
            )
        )
    subject = issuer = x509.Name(atributos)
    cert = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(issuer)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(not_before)
        .not_valid_after(not_after)
        .sign(key, hashes.SHA256())
    )
    return pkcs12.serialize_key_and_certificates(
        b"test", key, cert, None, BestAvailableEncryption(senha)
    )


def test_propriedades_pem(certificado_teste: CertificadoA1):
    assert certificado_teste.cert_pem.startswith(b"-----BEGIN CERTIFICATE-----")
    assert b"PRIVATE KEY" in certificado_teste.key_pem


def test_validade_restante_dias(certificado_teste: CertificadoA1):
    assert certificado_teste.validade_restante_dias() >= 0


def test_certificado_expirado_levanta_erro():
    agora = datetime.datetime.now(datetime.timezone.utc)
    pfx = _gerar_pfx(agora - datetime.timedelta(days=2), agora - datetime.timedelta(days=1))
    with pytest.raises(CertificadoExpiradoError):
        CertificadoA1(pfx_bytes=pfx, senha=b"test")


def test_certificado_ainda_nao_valido_levanta_erro():
    agora = datetime.datetime.now(datetime.timezone.utc)
    pfx = _gerar_pfx(agora + datetime.timedelta(days=1), agora + datetime.timedelta(days=2))
    with pytest.raises(CertificadoError):
        CertificadoA1(pfx_bytes=pfx, senha=b"test")


def test_senha_incorreta_levanta_erro():
    agora = datetime.datetime.now(datetime.timezone.utc)
    pfx = _gerar_pfx(agora - datetime.timedelta(days=1), agora + datetime.timedelta(days=1))
    with pytest.raises(Exception):
        CertificadoA1(pfx_bytes=pfx, senha=b"senha-errada")


def test_extrai_cnpj_do_subject():
    agora = datetime.datetime.now(datetime.timezone.utc)
    pfx = _gerar_pfx(
        agora - datetime.timedelta(days=1),
        agora + datetime.timedelta(days=1),
        com_cnpj=True,
    )
    cert = CertificadoA1(pfx_bytes=pfx, senha=b"test")
    assert cert.cnpj_ou_cpf_titular == "33390170000189"


def test_titular_ausente_retorna_none(certificado_teste: CertificadoA1):
    assert certificado_teste.cnpj_ou_cpf_titular is None
