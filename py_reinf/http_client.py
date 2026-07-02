import logging
import time
from dataclasses import dataclass

import requests
from requests_pkcs12 import Pkcs12Adapter

from .certificado import CertificadoA1
from .config import Ambiente
from .exceptions import (
    CertificadoInvalidoNaConexaoError,
    ConsultaComOcorrenciasError,
    ErroInternoReinfError,
    EventoNaoEncontradoError,
    LoteNaoEncontradoError,
    LoteRejeitadoError,
    MediaTypeInvalidoError,
    MetodoNaoPermitidoError,
    RateLimitError,
    ReinfHttpError,
    ServicoIndisponivelError,
    TamanhoMensagemExcedidoError,
)

logger = logging.getLogger("py_reinf")

MAPEAMENTO_ENVIO = {
    405: MetodoNaoPermitidoError,
    413: TamanhoMensagemExcedidoError,
    415: MediaTypeInvalidoError,
    422: LoteRejeitadoError,
    429: RateLimitError,
    495: CertificadoInvalidoNaConexaoError,
    496: CertificadoInvalidoNaConexaoError,
    500: ErroInternoReinfError,
    503: ServicoIndisponivelError,
}

MAPEAMENTO_CONSULTA_LOTE = {
    404: LoteNaoEncontradoError,
    405: MetodoNaoPermitidoError,
    422: ConsultaComOcorrenciasError,
    429: RateLimitError,
    495: CertificadoInvalidoNaConexaoError,
    496: CertificadoInvalidoNaConexaoError,
    500: ErroInternoReinfError,
    503: ServicoIndisponivelError,
}

MAPEAMENTO_CONSULTA_RECIBO = {
    404: EventoNaoEncontradoError,
    422: ConsultaComOcorrenciasError,
    429: RateLimitError,
    495: CertificadoInvalidoNaConexaoError,
    496: CertificadoInvalidoNaConexaoError,
    500: ErroInternoReinfError,
    503: ServicoIndisponivelError,
}

MAPEAMENTOS = {
    "envio": MAPEAMENTO_ENVIO,
    "consulta_lote": MAPEAMENTO_CONSULTA_LOTE,
    "consulta_recibo": MAPEAMENTO_CONSULTA_RECIBO,
}


@dataclass
class RetryConfig:
    max_tentativas: int = 3
    espera_inicial_s: float = 5.0
    fator_backoff: float = 2.0
    codigos_retry: frozenset = frozenset({429, 500, 503})


class ReinfHttpClient:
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

    def post_xml(self, url: str, xml_bytes: bytes, contexto: str) -> requests.Response:
        headers = {"Content-Type": "application/xml"}
        return self._executar_com_retry(
            self._session.post,
            url,
            data=xml_bytes,
            headers=headers,
            contexto=contexto,
            sucesso={201},
        )

    def get(self, url: str, contexto: str) -> requests.Response:
        return self._executar_com_retry(
            self._session.get,
            url,
            contexto=contexto,
            sucesso={200},
        )

    def _executar_com_retry(self, metodo_http, *args, contexto: str, sucesso=None, **kwargs):
        sucesso = sucesso or {200}
        tentativa = 0
        espera = self.retry_config.espera_inicial_s

        while True:
            tentativa += 1
            logger.debug("HTTP %s tentativa %s contexto=%s", metodo_http.__name__, tentativa, contexto)
            response = metodo_http(*args, timeout=self.timeout, **kwargs)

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
                    "HTTP %s, retentando em %.1fs (tentativa %s/%s)",
                    response.status_code,
                    espera,
                    tentativa,
                    self.retry_config.max_tentativas,
                )
                time.sleep(espera)
                espera *= self.retry_config.fator_backoff
                continue

            self._levantar_erro_http(response, contexto)

    def _levantar_erro_http(self, response: requests.Response, contexto: str):
        mapeamento = MAPEAMENTOS.get(contexto, {})
        exc_cls = mapeamento.get(response.status_code, ReinfHttpError)
        corpo = response.content
        mensagem = f"HTTP {response.status_code} em {contexto}"
        raise exc_cls(mensagem, status_code=response.status_code, corpo_resposta=corpo)
