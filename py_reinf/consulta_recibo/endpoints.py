from dataclasses import dataclass

from .respostas import (
    PeriodoValidade,
    PeriodoValidadeR1050,
    PeriodoValidadeR1070,
    ReciboEvento,
    ReciboFechamento,
    ReciboR4099,
)


@dataclass(frozen=True)
class EndpointReciboEvento:
    codigo: str
    template_path: str
    parametros_obrigatorios: tuple[str, ...]
    dataclass_resposta: type


ENDPOINTS: dict[str, EndpointReciboEvento] = {
    "R-1000": EndpointReciboEvento(
        "R-1000", "/R1000/{tp_insc}/{nr_insc}", ("tp_insc", "nr_insc"), PeriodoValidade
    ),
    "R-1050": EndpointReciboEvento(
        "R-1050", "/R1050/{tp_insc}/{nr_insc}", ("tp_insc", "nr_insc"), PeriodoValidadeR1050
    ),
    "R-1070": EndpointReciboEvento(
        "R-1070", "/R1070/{tp_insc}/{nr_insc}", ("tp_insc", "nr_insc"), PeriodoValidadeR1070
    ),
    "R-2010": EndpointReciboEvento(
        "R-2010",
        "/R2010/{tp_insc}/{nr_insc}/{per_apur}/{tp_insc_estab}/{nr_insc_estab}/{cnpj_prestador}",
        ("tp_insc", "nr_insc", "per_apur", "tp_insc_estab", "nr_insc_estab", "cnpj_prestador"),
        ReciboEvento,
    ),
    "R-2020": EndpointReciboEvento(
        "R-2020",
        "/R2020/{tp_insc}/{nr_insc}/{per_apur}/{nr_insc_estab_prest}/{tp_insc_tomador}/{nr_insc_tomador}",
        ("tp_insc", "nr_insc", "per_apur", "nr_insc_estab_prest", "tp_insc_tomador", "nr_insc_tomador"),
        ReciboEvento,
    ),
    "R-2030": EndpointReciboEvento(
        "R-2030", "/R2030/{tp_insc}/{nr_insc}/{per_apur}/{nr_insc_estab}",
        ("tp_insc", "nr_insc", "per_apur", "nr_insc_estab"), ReciboEvento,
    ),
    "R-2040": EndpointReciboEvento(
        "R-2040", "/R2040/{tp_insc}/{nr_insc}/{per_apur}/{nr_insc_estab}",
        ("tp_insc", "nr_insc", "per_apur", "nr_insc_estab"), ReciboEvento,
    ),
    "R-2050": EndpointReciboEvento(
        "R-2050", "/R2050/{tp_insc}/{nr_insc}/{per_apur}/{nr_insc_estab}",
        ("tp_insc", "nr_insc", "per_apur", "nr_insc_estab"), ReciboEvento,
    ),
    "R-2055": EndpointReciboEvento(
        "R-2055",
        "/R2055/{tp_insc}/{nr_insc}/{per_apur}/{tp_insc_adq}/{nr_insc_adq}/{tp_insc_prod}/{nr_insc_prod}",
        ("tp_insc", "nr_insc", "per_apur", "tp_insc_adq", "nr_insc_adq", "tp_insc_prod", "nr_insc_prod"),
        ReciboEvento,
    ),
    "R-2060": EndpointReciboEvento(
        "R-2060", "/R2060/{tp_insc}/{nr_insc}/{per_apur}/{tp_insc_estab}/{nr_insc_estab}",
        ("tp_insc", "nr_insc", "per_apur", "tp_insc_estab", "nr_insc_estab"), ReciboEvento,
    ),
    "R-2098": EndpointReciboEvento(
        "R-2098", "/R2098/{tp_insc}/{nr_insc}/{per_apur}",
        ("tp_insc", "nr_insc", "per_apur"), ReciboEvento,
    ),
    "R-2099": EndpointReciboEvento(
        "R-2099", "/R2099/{tp_insc}/{nr_insc}/{per_apur}",
        ("tp_insc", "nr_insc", "per_apur"), ReciboFechamento,
    ),
    "R-3010": EndpointReciboEvento(
        "R-3010", "/R3010/{tp_insc}/{nr_insc}/{dt_apur}/{nr_insc_estabelecimento}",
        ("tp_insc", "nr_insc", "dt_apur", "nr_insc_estabelecimento"), ReciboEvento,
    ),
    "R-4010": EndpointReciboEvento(
        "R-4010", "/R4010/{tp_insc}/{nr_insc}/{per_apur}/{tp_insc_estab}/{nr_insc_estab}/{cpf_benef}",
        ("tp_insc", "nr_insc", "per_apur", "tp_insc_estab", "nr_insc_estab", "cpf_benef"), ReciboEvento,
    ),
    "R-4010-SEM-CPF": EndpointReciboEvento(
        "R-4010",
        "/R4010/semCpfBeneficiario/{tp_insc}/{nr_insc}/{per_apur}/{tp_insc_estab}/{nr_insc_estab}",
        ("tp_insc", "nr_insc", "per_apur", "tp_insc_estab", "nr_insc_estab"), ReciboEvento,
    ),
    "R-4020": EndpointReciboEvento(
        "R-4020", "/R4020/{tp_insc}/{nr_insc}/{per_apur}/{tp_insc_estab}/{nr_insc_estab}/{cnpj_benef}",
        ("tp_insc", "nr_insc", "per_apur", "tp_insc_estab", "nr_insc_estab", "cnpj_benef"), ReciboEvento,
    ),
    "R-4020-SEM-CNPJ": EndpointReciboEvento(
        "R-4020",
        "/R4020/semCnpjBeneficiario/{tp_insc}/{nr_insc}/{per_apur}/{tp_insc_estab}/{nr_insc_estab}",
        ("tp_insc", "nr_insc", "per_apur", "tp_insc_estab", "nr_insc_estab"), ReciboEvento,
    ),
    "R-4040": EndpointReciboEvento(
        "R-4040", "/R4040/{tp_insc}/{nr_insc}/{per_apur}/{tp_insc_estab}/{nr_insc_estab}",
        ("tp_insc", "nr_insc", "per_apur", "tp_insc_estab", "nr_insc_estab"), ReciboEvento,
    ),
    "R-4080": EndpointReciboEvento(
        "R-4080",
        "/R4080/{tp_insc}/{nr_insc}/{per_apur}/{tp_insc_estab}/{nr_insc_estab}/{cnpj_fonte}",
        ("tp_insc", "nr_insc", "per_apur", "tp_insc_estab", "nr_insc_estab", "cnpj_fonte"), ReciboEvento,
    ),
    "R-4099": EndpointReciboEvento(
        "R-4099", "/R4099/{tp_insc}/{nr_insc}/{per_apur}",
        ("tp_insc", "nr_insc", "per_apur"), ReciboR4099,
    ),
}
