from dataclasses import dataclass
from datetime import datetime, timezone

from cryptography.hazmat.primitives.serialization import (
    Encoding,
    NoEncryption,
    PrivateFormat,
    pkcs12,
)
from cryptography.x509 import Certificate

from .exceptions import CertificadoError, CertificadoExpiradoError


@dataclass
class CertificadoA1:
    """Certificado digital A1 (PFX/P12) para mTLS e assinatura XML."""

    pfx_bytes: bytes
    senha: bytes
    _chave_privada: object = None
    _certificado: Certificate = None
    _cadeia_adicional: list = None

    @classmethod
    def from_file(cls, caminho: str, senha: str) -> "CertificadoA1":
        with open(caminho, "rb") as f:
            return cls(pfx_bytes=f.read(), senha=senha.encode())

    def __post_init__(self):
        self._chave_privada, self._certificado, self._cadeia_adicional = (
            pkcs12.load_key_and_certificates(self.pfx_bytes, self.senha)
        )
        if self._certificado is None or self._chave_privada is None:
            raise CertificadoError("PFX invalido: certificado ou chave privada ausente.")
        self._validar_vigencia()

    def _validar_vigencia(self):
        agora = datetime.now(timezone.utc)
        not_after = self._certificado.not_valid_after_utc
        not_before = self._certificado.not_valid_before_utc
        if agora > not_after:
            raise CertificadoExpiradoError(
                f"Certificado expirado em {not_after.isoformat()}"
            )
        if agora < not_before:
            raise CertificadoError("Certificado ainda nao esta valido.")

    @property
    def cert_pem(self) -> bytes:
        return self._certificado.public_bytes(Encoding.PEM)

    @property
    def key_pem(self) -> bytes:
        return self._chave_privada.private_bytes(
            Encoding.PEM, PrivateFormat.PKCS8, NoEncryption()
        )

    @property
    def cnpj_ou_cpf_titular(self) -> str | None:
        """Extrai CNPJ/CPF do Subject do certificado ICP-Brasil, se presente."""
        for attr in self._certificado.subject:
            oid = attr.oid.dotted_string
            if oid in ("2.16.76.1.3.3", "2.16.76.1.3.1"):
                valor = attr.value
                if isinstance(valor, bytes):
                    valor = valor.decode("utf-8", errors="ignore")
                digitos = "".join(filter(str.isdigit, str(valor)))
                return digitos or None
        return None

    def validade_restante_dias(self) -> int:
        agora = datetime.now(timezone.utc)
        delta = self._certificado.not_valid_after_utc - agora
        return max(0, delta.days)


class CertificadoBase:
    """Interface para extensao futura (ex.: certificado A3 via PKCS#11)."""

    @property
    def cert_pem(self) -> bytes:
        raise NotImplementedError

    @property
    def key_pem(self) -> bytes:
        raise NotImplementedError
