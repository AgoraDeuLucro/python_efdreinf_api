import functools
import re
import time
from collections.abc import Callable
from typing import Any

from lxml import etree

from .assinatura import assinar_evento_xml
from .certificado import CertificadoA1
from .config import BASE_URLS, Ambiente
from .consulta_recibo.endpoints import ENDPOINTS
from .consulta_recibo.respostas import (
    AplicacaoRecepcao,
    PeriodoValidade,
    PeriodoValidadeR1050,
    PeriodoValidadeR1070,
    ReciboEvento,
    ReciboFechamento,
    ReciboR4099,
    SituacaoEvento,
)
from .eventos.base import EventoBase
from .eventos.r1000 import EventoR1000
from .exceptions import AmbienteInconsistenteError, EventoNaoEncontradoError
from .http_client import ReinfHttpClient, RetryConfig
from .lote import CdRespostaLote, LoteBuilder, ProtocoloLote, RetornoLote
from .parsers import parse_protocolo_lote, parse_retorno_lote


_PER_APUR_RE = re.compile(r"^\d{4}-\d{2}$")


def _texto(elem, tag: str, default=None):
    # `.find()` (ElementPath) nao suporta o predicado `local-name()`; usa-se `.xpath()`
    # para lidar com respostas XML com namespace.
    for filho in elem.xpath(f".//*[local-name()='{tag}']"):
        if filho.text:
            return filho.text.strip()
    return default


def parse_lista_recibos(xml_bytes: bytes, dataclass_resposta: type) -> list[Any]:
    raiz = etree.fromstring(xml_bytes)
    resultados = []

    if dataclass_resposta is PeriodoValidade:
        for grupo in raiz.iter():
            if grupo.tag.endswith("ideContri") or grupo.tag.endswith("periodo"):
                ini = _texto(grupo, "iniValid")
                if ini:
                    resultados.append(
                        PeriodoValidade(ini_valid=ini, fim_valid=_texto(grupo, "fimValid"))
                    )
        if not resultados:
            for ini_elem in raiz.iter():
                if ini_elem.tag.endswith("iniValid") and ini_elem.text:
                    pai = ini_elem.getparent()
                    resultados.append(
                        PeriodoValidade(
                            ini_valid=ini_elem.text.strip(),
                            fim_valid=_texto(pai, "fimValid") if pai is not None else None,
                        )
                    )
        return resultados

    if dataclass_resposta is PeriodoValidadeR1050:
        for grupo in raiz.iter():
            ini = _texto(grupo, "iniValid")
            if ini:
                resultados.append(
                    PeriodoValidadeR1050(
                        ini_valid=ini,
                        fim_valid=_texto(grupo, "fimValid"),
                        tp_ent_lig=int(_texto(grupo, "tpEntLig") or 0),
                        cnpj_lig=_texto(grupo, "cnpjLig") or "",
                    )
                )
        return resultados

    if dataclass_resposta is PeriodoValidadeR1070:
        for grupo in raiz.iter():
            ini = _texto(grupo, "iniValid")
            if ini:
                resultados.append(
                    PeriodoValidadeR1070(
                        ini_valid=ini,
                        fim_valid=_texto(grupo, "fimValid"),
                        tp_proc=int(_texto(grupo, "tpProc") or 0),
                        nr_proc=_texto(grupo, "nrProc") or "",
                    )
                )
        return resultados

    for grupo in raiz.iter():
        dh = _texto(grupo, "dhRecepcao") or _texto(grupo, "dhProcessamento")
        nr_recibo = _texto(grupo, "nrRecibo")
        id_evento = _texto(grupo, "idEvento") or _texto(grupo, "Id")
        if not (dh or nr_recibo or id_evento):
            continue
        situacao = _texto(grupo, "situacaoEvento") or _texto(grupo, "indSit")
        aplicacao = _texto(grupo, "aplicacaoRecepcao") or _texto(grupo, "aplicRecep")

        if dataclass_resposta is ReciboFechamento:
            resultados.append(
                ReciboFechamento(
                    data_hora_recepcao=dh or "",
                    nr_protocolo=_texto(grupo, "nrProtocolo") or "",
                    nr_recibo=nr_recibo,
                    id_evento=id_evento or "",
                    situacao_evento=SituacaoEvento(int(situacao)) if situacao else SituacaoEvento.ATIVO,
                    aplicacao_recepcao=AplicacaoRecepcao(int(aplicacao)) if aplicacao else AplicacaoRecepcao.API_LOTE_ASSINCRONO,
                )
            )
        elif dataclass_resposta is ReciboR4099:
            resultados.append(
                ReciboR4099(
                    data_hora_recepcao=dh or "",
                    nr_recibo=nr_recibo or "",
                    id_evento=id_evento or "",
                    situacao_evento=SituacaoEvento(int(situacao)) if situacao else SituacaoEvento.ATIVO,
                    aplicacao_recepcao=AplicacaoRecepcao(int(aplicacao)) if aplicacao else AplicacaoRecepcao.API_LOTE_ASSINCRONO,
                )
            )
        else:
            resultados.append(
                ReciboEvento(
                    data_hora_recepcao=dh or "",
                    nr_recibo=nr_recibo or "",
                    id_evento=id_evento or "",
                    situacao_evento=SituacaoEvento(int(situacao)) if situacao else SituacaoEvento.ATIVO,
                    aplicacao_recepcao=AplicacaoRecepcao(int(aplicacao)) if aplicacao else AplicacaoRecepcao.API_LOTE_ASSINCRONO,
                )
            )
    return resultados


class ReinfClient:
    def __init__(
        self,
        certificado: CertificadoA1,
        ambiente: Ambiente,
        retry_config: RetryConfig | None = None,
        timeout: float = 60.0,
        validador_xsd: Callable[[bytes], None] | None = None,
    ):
        self.certificado = certificado
        self.ambiente = ambiente
        self.validador_xsd = validador_xsd
        self._http = ReinfHttpClient(certificado, ambiente, retry_config, timeout)

    def montar_lote(self, eventos: list[EventoBase]) -> bytes:
        self._validar_ambiente_consistente(eventos)
        assinar_fn = functools.partial(assinar_evento_xml, certificado=self.certificado)
        xml_lote = LoteBuilder(eventos).construir_xml_assinado(assinar_fn)
        if self.validador_xsd:
            self.validador_xsd(xml_lote)
        return xml_lote

    def enviar_lote(self, xml_lote: bytes) -> ProtocoloLote:
        url = BASE_URLS[self.ambiente]["recepcao_lotes"]
        response = self._http.post_xml(url, xml_lote, contexto="envio")
        return parse_protocolo_lote(response.content)

    def consultar_lote(self, numero_protocolo: str) -> RetornoLote:
        url = BASE_URLS[self.ambiente]["consulta_lotes"].format(
            numero_protocolo=numero_protocolo
        )
        response = self._http.get(url, contexto="consulta_lote")
        return parse_retorno_lote(response.content)

    def aguardar_processamento(
        self,
        numero_protocolo: str,
        intervalo_s: float = 10.0,
        timeout_s: float = 120.0,
    ) -> RetornoLote:
        inicio = time.time()
        while True:
            retorno = self.consultar_lote(numero_protocolo)
            if retorno.cd_resposta != CdRespostaLote.EM_PROCESSAMENTO:
                return retorno
            if time.time() - inicio > timeout_s:
                return retorno
            time.sleep(intervalo_s)

    def _consultar_recibo_generico(self, chave_endpoint: str, **kwargs) -> list[Any]:
        endpoint = ENDPOINTS[chave_endpoint]
        for param in endpoint.parametros_obrigatorios:
            if param not in kwargs or kwargs[param] is None:
                raise ValueError(f"Parametro obrigatorio ausente: {param}")
        if "per_apur" in kwargs and kwargs["per_apur"]:
            if not _PER_APUR_RE.match(str(kwargs["per_apur"])):
                raise ValueError("per_apur deve estar no formato AAAA-MM.")

        path = endpoint.template_path.format(**kwargs)
        url = BASE_URLS[self.ambiente]["consulta_recibo"] + path
        try:
            response = self._http.get(url, contexto="consulta_recibo")
            return parse_lista_recibos(response.content, endpoint.dataclass_resposta)
        except EventoNaoEncontradoError:
            return []

    def consultar_recibo_r1000(self, tp_insc: int, nr_insc: str) -> list[PeriodoValidade]:
        return self._consultar_recibo_generico("R-1000", tp_insc=tp_insc, nr_insc=nr_insc)

    def consultar_recibo_r1050(self, tp_insc: int, nr_insc: str) -> list[PeriodoValidadeR1050]:
        return self._consultar_recibo_generico("R-1050", tp_insc=tp_insc, nr_insc=nr_insc)

    def consultar_recibo_r1070(self, tp_insc: int, nr_insc: str) -> list[PeriodoValidadeR1070]:
        return self._consultar_recibo_generico("R-1070", tp_insc=tp_insc, nr_insc=nr_insc)

    def consultar_recibo_r2010(self, tp_insc, nr_insc, per_apur, tp_insc_estab, nr_insc_estab, cnpj_prestador):
        return self._consultar_recibo_generico(
            "R-2010", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
            tp_insc_estab=tp_insc_estab, nr_insc_estab=nr_insc_estab, cnpj_prestador=cnpj_prestador,
        )

    def consultar_recibo_r2020(self, tp_insc, nr_insc, per_apur, nr_insc_estab_prest, tp_insc_tomador, nr_insc_tomador):
        return self._consultar_recibo_generico(
            "R-2020", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
            nr_insc_estab_prest=nr_insc_estab_prest, tp_insc_tomador=tp_insc_tomador,
            nr_insc_tomador=nr_insc_tomador,
        )

    def consultar_recibo_r2030(self, tp_insc, nr_insc, per_apur, nr_insc_estab):
        return self._consultar_recibo_generico(
            "R-2030", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur, nr_insc_estab=nr_insc_estab,
        )

    def consultar_recibo_r2040(self, tp_insc, nr_insc, per_apur, nr_insc_estab):
        return self._consultar_recibo_generico(
            "R-2040", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur, nr_insc_estab=nr_insc_estab,
        )

    def consultar_recibo_r2050(self, tp_insc, nr_insc, per_apur, nr_insc_estab):
        return self._consultar_recibo_generico(
            "R-2050", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur, nr_insc_estab=nr_insc_estab,
        )

    def consultar_recibo_r2055(self, tp_insc, nr_insc, per_apur, tp_insc_adq, nr_insc_adq, tp_insc_prod, nr_insc_prod):
        return self._consultar_recibo_generico(
            "R-2055", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
            tp_insc_adq=tp_insc_adq, nr_insc_adq=nr_insc_adq, tp_insc_prod=tp_insc_prod, nr_insc_prod=nr_insc_prod,
        )

    def consultar_recibo_r2060(self, tp_insc, nr_insc, per_apur, tp_insc_estab, nr_insc_estab):
        return self._consultar_recibo_generico(
            "R-2060", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
            tp_insc_estab=tp_insc_estab, nr_insc_estab=nr_insc_estab,
        )

    def consultar_recibo_r2098(self, tp_insc, nr_insc, per_apur):
        return self._consultar_recibo_generico(
            "R-2098", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
        )

    def consultar_recibo_r2099(self, tp_insc, nr_insc, per_apur):
        return self._consultar_recibo_generico(
            "R-2099", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
        )

    def consultar_recibo_r3010(self, tp_insc, nr_insc, dt_apur, nr_insc_estabelecimento):
        return self._consultar_recibo_generico(
            "R-3010", tp_insc=tp_insc, nr_insc=nr_insc, dt_apur=dt_apur,
            nr_insc_estabelecimento=nr_insc_estabelecimento,
        )

    def consultar_recibo_r4010(self, tp_insc, nr_insc, per_apur, tp_insc_estab, nr_insc_estab, cpf_benef=None):
        chave = "R-4010" if cpf_benef else "R-4010-SEM-CPF"
        params = dict(
            tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
            tp_insc_estab=tp_insc_estab, nr_insc_estab=nr_insc_estab,
        )
        if cpf_benef:
            params["cpf_benef"] = cpf_benef
        return self._consultar_recibo_generico(chave, **params)

    def consultar_recibo_r4020(self, tp_insc, nr_insc, per_apur, tp_insc_estab, nr_insc_estab, cnpj_benef=None):
        chave = "R-4020" if cnpj_benef else "R-4020-SEM-CNPJ"
        params = dict(
            tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
            tp_insc_estab=tp_insc_estab, nr_insc_estab=nr_insc_estab,
        )
        if cnpj_benef:
            params["cnpj_benef"] = cnpj_benef
        return self._consultar_recibo_generico(chave, **params)

    def consultar_recibo_r4040(self, tp_insc, nr_insc, per_apur, tp_insc_estab, nr_insc_estab):
        return self._consultar_recibo_generico(
            "R-4040", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
            tp_insc_estab=tp_insc_estab, nr_insc_estab=nr_insc_estab,
        )

    def consultar_recibo_r4080(self, tp_insc, nr_insc, per_apur, tp_insc_estab, nr_insc_estab, cnpj_fonte):
        return self._consultar_recibo_generico(
            "R-4080", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
            tp_insc_estab=tp_insc_estab, nr_insc_estab=nr_insc_estab, cnpj_fonte=cnpj_fonte,
        )

    def consultar_recibo_r4099(self, tp_insc, nr_insc, per_apur):
        return self._consultar_recibo_generico(
            "R-4099", tp_insc=tp_insc, nr_insc=nr_insc, per_apur=per_apur,
        )

    def limpar_base_producao_restrita(self, tp_insc: int, nr_insc: str) -> ProtocoloLote:
        if self.ambiente != Ambiente.PRODUCAO_RESTRITA:
            raise AmbienteInconsistenteError(
                "limpar_base_producao_restrita so pode ser usado em Producao Restrita."
            )
        evento = EventoR1000.para_limpar_base_producao_restrita(tp_insc, nr_insc)
        xml_lote = self.montar_lote([evento])
        return self.enviar_lote(xml_lote)

    def _validar_ambiente_consistente(self, eventos: list[EventoBase]):
        for evento in eventos:
            if evento.ide_evento.tp_amb != self.ambiente:
                raise AmbienteInconsistenteError(
                    f"Evento {evento.id_evento} tem tpAmb={evento.ide_evento.tp_amb} mas o "
                    f"cliente esta configurado para {self.ambiente}."
                )
