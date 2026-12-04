"""Cliente SOAP 1.1 (Document/Literal) para os webservices do eSocial."""

from __future__ import annotations

import logging
import time
from typing import Any

import requests
from lxml import etree
from requests_pkcs12 import Pkcs12Adapter

from py_reinf.certificado import CertificadoA1
from py_reinf.config import Ambiente
from py_reinf.http_client import RetryConfig
from py_reinf.xml_utils import serializar_xml

from .config import NAMESPACE_SOAP
from .exceptions import ESocialSoapFaultError

logger = logging.getLogger("py_reinf.esocial")


class ESocialSoapClient:
    """Cliente HTTP/SOAP com mTLS (certificado A1) e retry configuravel.

    Args:
        certificado: Certificado A1 (PFX) para autenticacao mutua TLS 1.2.
        ambiente: Ambiente eSocial (producao ou producao restrita).
        retry_config: Configuracao de retentativas (reutiliza ``RetryConfig`` da REINF).
        timeout: Timeout em segundos por requisicao.

    Documentação:
        Manual eSocial v1.16 §6.4 (SOAP 1.1 Document/Literal), §6.9.
    """

    def __init__(
        self,
        certificado: CertificadoA1,
        ambiente: Ambiente,
        retry_config: RetryConfig | None = None,
        timeout: float = 60.0,
    ):
        self.certificado = certificado
        self.ambiente = ambiente
        self.retry_config = retry_config or RetryConfig()
        self.timeout = timeout
        self._session = requests.Session()
        self._session.mount(
            "https://",
            Pkcs12Adapter(
                pkcs12_data=certificado.pfx_bytes,
                pkcs12_password=certificado.senha,
            ),
        )

    def montar_envelope(
        self,
        corpo_elemento: etree._Element,
        xmlns_extra: dict[str, str] | None = None,
    ) -> bytes:
        """Monta o Envelope SOAP 1.1 com o corpo informado.

        Args:
            corpo_elemento: Elemento XML a inserir em ``soap:Body``.
            xmlns_extra: Namespaces adicionais no Envelope (ex.: ``v1`` do servico).

        Returns:
            Bytes do Envelope SOAP serializado (com declaracao XML).

        Documentação:
            Manual eSocial v1.16 §6.4; WS-I Basic Profile 1.1.
        """
        nsmap: dict[str | None, str] = {"soap": NAMESPACE_SOAP}
        if xmlns_extra:
            nsmap.update(xmlns_extra)
        envelope = etree.Element(f"{{{NAMESPACE_SOAP}}}Envelope", nsmap=nsmap)
        body = etree.SubElement(envelope, f"{{{NAMESPACE_SOAP}}}Body")
        body.append(corpo_elemento)
        return serializar_xml(envelope, com_declaracao=True)

    def post_soap(
        self,
        url: str,
        envelope_bytes: bytes,
        soap_action: str,
        sucesso: set[int] | None = None,
    ) -> bytes:
        """Envia POST SOAP 1.1 e devolve o corpo da resposta.

        Args:
            url: Endpoint HTTPS do webservice.
            envelope_bytes: Envelope SOAP completo.
            soap_action: Valor do cabecalho ``SOAPAction``.
            sucesso: Codigos HTTP considerados sucesso (padrao ``{200}``).

        Returns:
            Conteudo bruto da resposta HTTP.

        Raises:
            ESocialSoapFaultError: Se a resposta contiver ``Fault`` SOAP.
            requests.HTTPError: Se o status HTTP nao for de sucesso apos retries.

        Documentação:
            Manual eSocial v1.16 — Content-Type ``text/xml``, cabecalho SOAPAction.
        """
        headers = {
            "Content-Type": "text/xml; charset=utf-8",
            "SOAPAction": f'"{soap_action}"',
        }
        response = self._executar_com_retry(
            url,
            envelope_bytes,
            headers,
            sucesso=sucesso or {200},
        )
        self._verificar_fault(response.content)
        return response.content

    def _executar_com_retry(
        self,
        url: str,
        data: bytes,
        headers: dict[str, str],
        sucesso: set[int],
    ) -> requests.Response:
        tentativa = 0
        espera = self.retry_config.espera_inicial_s
        while True:
            tentativa += 1
            logger.debug("SOAP POST tentativa %s url=%s", tentativa, url)
            response = self._session.post(
                url, data=data, headers=headers, timeout=self.timeout
            )
            if response.status_code in sucesso:
                return response
            if (
                response.status_code in self.retry_config.codigos_retry
                and tentativa < self.retry_config.max_tentativas
            ):
                retry_after = response.headers.get("Retry-After")
                if retry_after and retry_after.isdigit():
                    espera = float(retry_after)
                logger.warning(
                    "HTTP %s, retentando em %.1fs (%s/%s)",
                    response.status_code,
                    espera,
                    tentativa,
                    self.retry_config.max_tentativas,
                )
                time.sleep(espera)
                espera *= self.retry_config.fator_backoff
                continue
            response.raise_for_status()
            return response

    def _verificar_fault(self, xml_bytes: bytes) -> None:
        try:
            raiz = etree.fromstring(xml_bytes)
        except etree.XMLSyntaxError:
            return
        faults = raiz.xpath("/*[local-name()='Envelope']/*[local-name()='Body']/*[local-name()='Fault']")
        if not faults:
            faults = raiz.xpath("//*[local-name()='Fault']")
        if not faults:
            return
        fault = faults[0]
        code = _texto_local(fault, "faultcode")
        string = _texto_local(fault, "faultstring")
        raise ESocialSoapFaultError(
            f"SOAP Fault: {string or code or 'desconhecido'}",
            fault_code=code,
            fault_string=string,
        )


def _texto_local(elem: etree._Element, local_name: str) -> str | None:
    for filho in elem.xpath(f".//*[local-name()='{local_name}']"):
        if filho.text:
            return filho.text.strip()
    return None
