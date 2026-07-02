class ReinfError(Exception):
    """Erro base do py_reinf."""


class CertificadoError(ReinfError):
    pass


class CertificadoExpiradoError(CertificadoError):
    pass


class CertificadoInvalidoNaConexaoError(ReinfError):
    pass


class AssinaturaError(ReinfError):
    pass


class ValidacaoLocalError(ReinfError):
    pass


class AmbienteInconsistenteError(ValidacaoLocalError):
    pass


class TamanhoLoteExcedidoError(ValidacaoLocalError):
    pass


class QuantidadeEventosExcedidaError(ValidacaoLocalError):
    pass


class PrecedenciaEventosError(ValidacaoLocalError):
    pass


class FechamentoEmLoteMistoError(ValidacaoLocalError):
    pass


class ReinfHttpError(ReinfError):
    def __init__(self, mensagem, status_code=None, corpo_resposta=None):
        super().__init__(mensagem)
        self.status_code = status_code
        self.corpo_resposta = corpo_resposta


class MetodoNaoPermitidoError(ReinfHttpError):
    pass


class TamanhoMensagemExcedidoError(ReinfHttpError):
    pass


class MediaTypeInvalidoError(ReinfHttpError):
    pass


class LoteRejeitadoError(ReinfHttpError):
    pass


class ConsultaComOcorrenciasError(ReinfHttpError):
    pass


class RateLimitError(ReinfHttpError):
    pass


class LoteNaoEncontradoError(ReinfHttpError):
    pass


class EventoNaoEncontradoError(ReinfHttpError):
    pass


class ErroInternoReinfError(ReinfHttpError):
    pass


class ServicoIndisponivelError(ReinfHttpError):
    pass
