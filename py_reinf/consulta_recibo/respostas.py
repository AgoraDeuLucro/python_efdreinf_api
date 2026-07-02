from dataclasses import dataclass
from enum import IntEnum


class SituacaoEvento(IntEnum):
    ATIVO = 1
    RETIFICADO = 2
    EXCLUIDO = 3
    EM_PROCESSAMENTO = 4
    RECUSADO = 5


class AplicacaoRecepcao(IntEnum):
    WEBSERVICE_LOTE_SINCRONO = 1
    PORTAL_WEB = 2
    API_LOTE_ASSINCRONO = 3


@dataclass
class PeriodoValidade:
    ini_valid: str
    fim_valid: str | None = None


@dataclass
class PeriodoValidadeR1050(PeriodoValidade):
    tp_ent_lig: int = 0
    cnpj_lig: str = ""


@dataclass
class PeriodoValidadeR1070(PeriodoValidade):
    tp_proc: int = 0
    nr_proc: str = ""


@dataclass
class ReciboEvento:
    data_hora_recepcao: str
    nr_recibo: str
    id_evento: str
    situacao_evento: SituacaoEvento
    aplicacao_recepcao: AplicacaoRecepcao


@dataclass
class ReciboFechamento:
    data_hora_recepcao: str
    nr_protocolo: str
    nr_recibo: str | None
    id_evento: str
    situacao_evento: SituacaoEvento
    aplicacao_recepcao: AplicacaoRecepcao


@dataclass
class ReciboR4099:
    data_hora_recepcao: str
    nr_recibo: str
    id_evento: str
    situacao_evento: SituacaoEvento
    aplicacao_recepcao: AplicacaoRecepcao
