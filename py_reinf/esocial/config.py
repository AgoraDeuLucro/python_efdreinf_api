"""Configuracao de URLs, SOAPActions, namespaces e limites do eSocial.

Valores de SOAPAction / NS_SERVICO_* conferidos nos WSDL do Pacote de Comunicacao
eSocial v1.6 em ``schemas/esocial/wsdl/``. Namespaces de schema conferidos nos XSD
em ``schemas/esocial/comunicacao/`` e leiautes S-1.3.
"""

from py_reinf.config import Ambiente

# Limites confirmados no Manual v1.16
MAX_EVENTOS_POR_LOTE = 50
MAX_ITENS_DOWNLOAD = 50
# fonte: Manual v1.16 erro 612 (tamanho SOAP); XSD do pacote nao redefine o limite
MAX_TAMANHO_SOAP_BYTES = 750 * 1024

# Variaveis de ambiente obrigatorias para endpoints reais
ENV_ALLOW_PRODUCAO = "PY_REINF_ESOCIAL_ALLOW_PRODUCAO"
ENV_ALLOW_PRODUCAO_RESTRITA = "PY_REINF_ESOCIAL_ALLOW_PRODUCAO_RESTRITA"

NAMESPACE_BASE = "http://www.esocial.gov.br/schema"
# fonte: evtInfoEmpregador.xsd (pacote 2026-12-01_esquemas_xsd_v_s_01_03_00)
NAMESPACE_EVT_VERSAO = "v_S_01_03_00"
NAMESPACE_XMLDSIG = "http://www.w3.org/2000/09/xmldsig#"
NAMESPACE_SOAP = "http://schemas.xmlsoap.org/soap/envelope/"

# Namespaces de comunicacao — Pacote Comunicacao v1.6 / schemas/esocial/comunicacao/
# fonte: EnvioLoteEventos-v1_1_1.xsd
NAMESPACE_ENVIO_LOTE = f"{NAMESPACE_BASE}/lote/eventos/envio/v1_1_1"
# fonte: RetornoEnvioLoteEventos-v1_1_0.xsd
NAMESPACE_RETORNO_ENVIO = f"{NAMESPACE_BASE}/lote/eventos/envio/retornoEnvio/v1_1_0"
# fonte: ConsultaLoteEventos-v1_0_0.xsd (payload de entrada da consulta)
NAMESPACE_CONSULTA_LOTE = (
    f"{NAMESPACE_BASE}/lote/eventos/envio/consulta/retornoProcessamento/v1_0_0"
)
# fonte: RetornoProcessamentoLote-v1_3_0.xsd
NAMESPACE_RETORNO_PROCESSAMENTO = (
    f"{NAMESPACE_BASE}/lote/eventos/envio/retornoProcessamento/v1_3_0"
)
# Alias legado usado em cliente.py (consulta de entrada)
NAMESPACE_CONSULTA_RETORNO = NAMESPACE_CONSULTA_LOTE
# fonte: ConsultaIdentificadoresEventosEmpregador-v1_0_0.xsd
NAMESPACE_CONSULTA_IDENT_EMPREGADOR = (
    f"{NAMESPACE_BASE}/consulta/identificadores-eventos/empregador/v1_0_0"
)
# fonte: ConsultaIdentificadoresEventosTabela-v1_0_0.xsd
NAMESPACE_CONSULTA_IDENT_TABELA = (
    f"{NAMESPACE_BASE}/consulta/identificadores-eventos/tabela/v1_0_0"
)
# fonte: ConsultaIdentificadoresEventosTrabalhador-v1_0_0.xsd
NAMESPACE_CONSULTA_IDENT_TRABALHADOR = (
    f"{NAMESPACE_BASE}/consulta/identificadores-eventos/trabalhador/v1_0_0"
)
# fonte: RetornoConsultaIdentificadoresEventos-v1_0_0.xsd
NAMESPACE_RETORNO_IDENT = (
    f"{NAMESPACE_BASE}/consulta/identificadores-eventos/retorno/v1_0_0"
)
# fonte: SolicitacaoDownloadEventosPorId-v1_0_0.xsd
NAMESPACE_DOWNLOAD_POR_ID = f"{NAMESPACE_BASE}/download/solicitacao/id/v1_0_0"
# fonte: SolicitacaoDownloadEventosPorNrRecibo-v1_0_0.xsd
NAMESPACE_DOWNLOAD_POR_RECIBO = f"{NAMESPACE_BASE}/download/solicitacao/nrRecibo/v1_0_0"
# fonte: RetornoSolicitacaoDownloadEventos-v1_0_0.xsd
NAMESPACE_RETORNO_DOWNLOAD = f"{NAMESPACE_BASE}/download/solicitacao/retorno/v1_0_0"

# Namespaces dos wrappers SOAP (targetNamespace dos WSDL)
# fonte: WsEnviarLoteEventos-v1_1_0.wsdl
NS_SERVICO_ENVIO = (
    "http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/v1_1_0"
)
# fonte: WsConsultarLoteEventos-v1_1_0.wsdl
NS_SERVICO_CONSULTA = (
    "http://www.esocial.gov.br/servicos/empregador/lote/eventos/envio/"
    "consulta/retornoProcessamento/v1_1_0"
)
# fonte: WsConsultarIdentificadoresEventos-v1_0_0.wsdl
NS_SERVICO_IDENT = (
    "http://www.esocial.gov.br/servicos/empregador/consulta/identificadores-eventos/v1_0_0"
)
# fonte: WsSolicitarDownloadEventos-v1_0_0.wsdl
NS_SERVICO_DOWNLOAD = (
    "http://www.esocial.gov.br/servicos/empregador/download/solicitacao/v1_0_0"
)

# SOAPAction — atributo soap:operation/@soapAction dos WSDL acima
SOAP_ACTIONS = {
    # fonte: WsEnviarLoteEventos-v1_1_0.wsdl
    "EnviarLoteEventos": (
        f"{NS_SERVICO_ENVIO}/ServicoEnviarLoteEventos/EnviarLoteEventos"
    ),
    # fonte: WsConsultarLoteEventos-v1_1_0.wsdl
    "ConsultarLoteEventos": (
        f"{NS_SERVICO_CONSULTA}/ServicoConsultarLoteEventos/ConsultarLoteEventos"
    ),
    # fonte: WsConsultarIdentificadoresEventos-v1_0_0.wsdl
    "ConsultarIdentificadoresEventosEmpregador": (
        f"{NS_SERVICO_IDENT}/ServicoConsultarIdentificadoresEventos/"
        "ConsultarIdentificadoresEventosEmpregador"
    ),
    "ConsultarIdentificadoresEventosTabela": (
        f"{NS_SERVICO_IDENT}/ServicoConsultarIdentificadoresEventos/"
        "ConsultarIdentificadoresEventosTabela"
    ),
    "ConsultarIdentificadoresEventosTrabalhador": (
        f"{NS_SERVICO_IDENT}/ServicoConsultarIdentificadoresEventos/"
        "ConsultarIdentificadoresEventosTrabalhador"
    ),
    # fonte: WsSolicitarDownloadEventos-v1_0_0.wsdl
    "SolicitarDownloadEventosPorId": (
        f"{NS_SERVICO_DOWNLOAD}/ServicoSolicitarDownloadEventos/"
        "SolicitarDownloadEventosPorId"
    ),
    "SolicitarDownloadEventosPorNrRecibo": (
        f"{NS_SERVICO_DOWNLOAD}/ServicoSolicitarDownloadEventos/"
        "SolicitarDownloadEventosPorNrRecibo"
    ),
}

# Wrappers do Body SOAP (elemento filho do metodo) — WSDL types/xs:element
# fonte: WsConsultarIdentificadoresEventos-v1_0_0.wsdl
SOAP_BODY_PARAM_IDENT = {
    "ConsultarIdentificadoresEventosEmpregador": "consultaEventosEmpregador",
    "ConsultarIdentificadoresEventosTabela": "consultaEventosTabela",
    "ConsultarIdentificadoresEventosTrabalhador": "consultaEventosTrabalhador",
}
# fonte: WsSolicitarDownloadEventos-v1_0_0.wsdl — elemento "solicitacao"
SOAP_BODY_PARAM_DOWNLOAD = "solicitacao"
# fonte: WsEnviarLoteEventos-v1_1_0.wsdl — EnviarLoteEventos/loteEventos
# fonte: WsConsultarLoteEventos-v1_1_0.wsdl — ConsultarLoteEventos/consulta

BASE_URLS = {
    Ambiente.PRODUCAO: {
        "enviar_lote": (
            "https://webservices.envio.esocial.gov.br/servicos/empregador/"
            "enviarloteeventos/WsEnviarLoteEventos.svc"
        ),
        "consultar_lote": (
            "https://webservices.consulta.esocial.gov.br/servicos/empregador/"
            "consultarloteeventos/WsConsultarLoteEventos.svc"
        ),
        "consultar_identificadores": (
            "https://webservices.download.esocial.gov.br/servicos/empregador/"
            "dwlcirurgico/WsConsultarIdentificadoresEventos.svc"
        ),
        "solicitar_download": (
            "https://webservices.download.esocial.gov.br/servicos/empregador/"
            "dwlcirurgico/WsSolicitarDownloadEventos.svc"
        ),
    },
    Ambiente.PRODUCAO_RESTRITA: {
        "enviar_lote": (
            "https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/"
            "enviarloteeventos/WsEnviarLoteEventos.svc"
        ),
        "consultar_lote": (
            "https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/"
            "consultarloteeventos/WsConsultarLoteEventos.svc"
        ),
        "consultar_identificadores": (
            "https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/"
            "dwlcirurgico/WsConsultarIdentificadoresEventos.svc"
        ),
        "solicitar_download": (
            "https://webservices.producaorestrita.esocial.gov.br/servicos/empregador/"
            "dwlcirurgico/WsSolicitarDownloadEventos.svc"
        ),
    },
}

# Naturezas juridicas que exigem CNPJ completo (14) no Id (Manual §8.3)
NATUREZAS_CNPJ_COMPLETO_NO_ID = {"1015", "1040", "1074", "1163"}
