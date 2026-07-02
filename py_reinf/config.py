from enum import IntEnum

class Ambiente(IntEnum):
    PRODUCAO = 1
    PRODUCAO_RESTRITA = 2

BASE_URLS = {
    Ambiente.PRODUCAO: {
        "recepcao_lotes": "https://reinf.receita.economia.gov.br/recepcao/lotes",
        "consulta_lotes": "https://reinf.receita.economia.gov.br/consulta/lotes/{numero_protocolo}",
        "consulta_recibo": "https://reinf.receita.economia.gov.br/consulta/reciboevento",
    },
    Ambiente.PRODUCAO_RESTRITA: {
        "recepcao_lotes": "https://pre-reinf.receita.economia.gov.br/recepcao/lotes",
        "consulta_lotes": "https://pre-reinf.receita.economia.gov.br/consulta/lotes/{numero_protocolo}",
        "consulta_recibo": "https://pre-reinf.receita.economia.gov.br/consulta/reciboevento",
    },
}

MAX_EVENTOS_POR_LOTE = 50
MAX_TAMANHO_LOTE_BYTES = 54 * 1024 * 1024
MAX_EVENTOS_PRODUCAO_RESTRITA_POR_TIPO = 1000

LIMITES_PRODUCAO_RESTRITA = {
    "R-2010": {"idePrestServ_max": 5, "nfs_max": 10},
    "R-2020": {"ideTomador_max": 5, "nfs_max": 10},
}

NATUREZAS_JURIDICAS_ADM_PUBLICA_FEDERAL = {"101-5", "104-0", "107-4", "116-3", "134-1"}

NAMESPACE_BASE = "http://www.reinf.esocial.gov.br/schemas"
NAMESPACE_LOTE_ASSINCRONO = f"{NAMESPACE_BASE}/envioLoteEventosAssincrono/v1_00_00"
NAMESPACE_XMLDSIG = "http://www.w3.org/2000/09/xmldsig#"

SWAGGER_URLS_PRODUCAO_RESTRITA = {
    "recepcao": "https://pre-reinf.receita.economia.gov.br/recepcao/swagger/index.html",
    "consulta": "https://pre-reinf.receita.economia.gov.br/consulta/swagger/index.html",
}
