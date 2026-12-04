"""Excecoes especificas do eSocial, herdando das genericas de ``py_reinf.exceptions``."""

from py_reinf.exceptions import (
    CertificadoError,
    PrecedenciaEventosError,
    QuantidadeEventosExcedidaError,
    ReinfError,
)


class ESocialError(ReinfError):
    """Erro base da familia eSocial nesta biblioteca."""


class ESocialSoapFaultError(ESocialError):
    """SOAP Fault retornado pelo webservice do eSocial."""

    def __init__(self, mensagem: str, fault_code: str | None = None, fault_string: str | None = None):
        super().__init__(mensagem)
        self.fault_code = fault_code
        self.fault_string = fault_string


class ESocialLoteRejeitadoNivel1Error(ESocialError):
    """Lote rejeitado nas validacoes de nivel 1 (recepcao)."""

    def __init__(self, mensagem: str, cd_resposta: str | int | None = None, desc_resposta: str | None = None):
        super().__init__(mensagem)
        self.cd_resposta = cd_resposta
        self.desc_resposta = desc_resposta


class ESocialEventoErroNivel2Error(ESocialError):
    """Evento com erro nas validacoes de nivel 2 (processamento).

    Attributes:
        ocorrencias: Lista de ocorrencias retornadas para o evento.
        id_evento: Id do evento com erro, quando disponivel.
    """

    def __init__(
        self,
        mensagem: str,
        ocorrencias: list | None = None,
        id_evento: str | None = None,
    ):
        super().__init__(mensagem)
        self.ocorrencias = ocorrencias or []
        self.id_evento = id_evento


class ESocialCertificadoOuProcuracaoInvalidoError(ESocialError, CertificadoError):
    """Certificado digital ou procuracao eletronica invalida/ausente."""


class ESocialPrecedenciaError(ESocialError, PrecedenciaEventosError):
    """Violacao de precedencia ou de grupo unico no lote eSocial."""


class ESocialQuantidadeEventosExcedidaError(ESocialError, QuantidadeEventosExcedidaError):
    """Lote ou solicitacao de download excede o limite de 50 itens."""


class ESocialProducaoBloqueadaError(ESocialError):
    """Tentativa de usar ambiente de producao sem a variavel de ambiente explicita."""
