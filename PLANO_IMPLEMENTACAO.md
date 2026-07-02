# Plano de Implementação — `py_reinf`

> **Wrapper Python não oficial para a EFD-Reinf (Escrituração Fiscal Digital de Retenções e Outras Informações Fiscais)**
>
> Documento de planejamento para execução por outra IA/desenvolvedor. Baseado na análise completa do
> "EFD-Reinf — Manual de Orientação do Desenvolvedor" (Versão 2.7, Outubro/2025), 48 páginas.
>
> Este plano **substitui completamente** o wrapper do Bling (`py_bling`) que hoje existe neste
> repositório. A estrutura do `py_bling` (packaging com `setup.py`, licença MIT, padrão de
> `requests.Session`, rate limiting thread-safe, docstrings em português com exemplos) deve ser usada
> **apenas como referência de estilo/organização**. Todo o conteúdo de negócio do Bling deve ser removido.

---

## 0. Escopo e limitações (leia antes de tudo)

Isto é crítico e deve nortear as decisões de implementação. O manual analisado (48 páginas) cobre
**integralmente** a camada de **comunicação/protocolo** da EFD-Reinf:

- Padrões técnicos (XML, namespace, XSD, TLS, certificado digital, assinatura digital) — cap. 3
- Envio de lote (modelo assíncrono) — cap. 4
- Consulta de lote — cap. 5
- Consulta de recibo de evento (20 endpoints REST) — cap. 6
- Recomendações e boas práticas — cap. 7
- Produção Restrita (limites, regras, expurgo de dados) — cap. 8

Ele **NÃO contém** o leiaute completo (lista de campos, tipos, tamanhos, cardinalidade) do conteúdo de
negócio de cada evento (ex.: todos os campos de `infoRecEstab` do R-2010, ou de `idePrestServ`/`nfs`).
Isso está em documentos separados — os **Schemas XSD dos eventos** e o **"Manual de Orientação do
Contribuinte"**, publicados à parte pela Receita Federal/Serpro no portal do SPED, e não foram
fornecidos.

**Decisão confirmada com o usuário:** o pacote deve ter *builders tipados* (dataclasses) para todos os
eventos da família R. Como o conteúdo de negócio detalhado não está nesta fonte, o plano abaixo:

1. Implementa **100% do que o manual especifica com precisão total** (protocolo de comunicação, envio e
   consulta de lote, os 20 endpoints de consulta de recibo com parâmetros e leiaute de retorno completos,
   geração de ID de evento, assinatura digital, certificado, validadores de processo administrativo/
   judicial, regras de ambiente, boas práticas).
2. Define a **arquitetura completa e definitiva** para os builders tipados de eventos (classe base,
   registro de eventos, contrato de serialização/otimização de XML, categorização por precedência),
   de forma que sirva para **todos** os ~30 tipos de evento da família R.
3. Para os campos de negócio específicos de cada evento, cria o **scaffold** (dataclass com os campos
   que o próprio manual confirma literalmente — ex.: `classTrib` do R-1000 citado na seção 8.5) e deixa
   um `TODO` explícito e um checklist de preenchimento a partir do XSD oficial. **A IA executora NÃO deve
   inventar nomes/tipos/tamanhos de campos de negócio fiscal** — isso pode gerar rejeição real de
   escriturações. A Fase 6 deste plano detalha exatamente como obter e validar os XSDs oficiais antes de
   completar cada dataclass de evento.

Ou seja: a camada de transporte, protocolo, segurança e todas as consultas fica **100% pronta e
utilizável de imediato**; a camada de conteúdo de negócio de cada evento fica com **arquitetura pronta
e pontos de extensão claros**, aguardando os XSDs oficiais para ser finalizada campo a campo.

---

## 1. Visão geral da arquitetura

```mermaid
graph TB
    subgraph clientApp [Aplicacao do usuario]
        App[Codigo do contribuinte]
    end

    subgraph pyreinf [Pacote py_reinf]
        Cliente[ReinfClient - fachada de alto nivel]
        Eventos["eventos/ - dataclasses tipadas por evento"]
        Envelope["envelope.py - envelope XML generico"]
        Lote["lote.py - LoteBuilder / RetornoLote"]
        Assinatura["assinatura.py - XMLDSig via signxml"]
        Certificado["certificado.py - CertificadoA1 (PFX)"]
        HttpClient["http_client.py - sessao mTLS + retry"]
        Validadores["validadores/ - processo adm/judicial, inscricao"]
        Identificador["identificador.py - gerador de Id do evento"]
        XmlUtils["xml_utils.py - otimizacao e serializacao"]
        Config["config.py - Ambiente, URLs, limites"]
        Excecoes["exceptions.py - hierarquia de erros"]
        BoasPraticas["boas_praticas.py - precedencia, fechamento, tamanho de lote"]
    end

    subgraph reinfGov [Ambiente Nacional EFD-Reinf]
        RecepcaoAPI["POST /recepcao/lotes"]
        ConsultaLoteAPI["GET /consulta/lotes/{protocolo}"]
        ConsultaReciboAPI["GET /consulta/reciboevento/{endpoint}"]
    end

    App --> Cliente
    Cliente --> Eventos
    Cliente --> Lote
    Cliente --> BoasPraticas
    Eventos --> Envelope
    Envelope --> Identificador
    Envelope --> Assinatura
    Assinatura --> Certificado
    Lote --> XmlUtils
    Cliente --> HttpClient
    HttpClient --> Certificado
    HttpClient --> Validadores
    HttpClient --> Config
    HttpClient --> Excecoes
    HttpClient --> RecepcaoAPI
    HttpClient --> ConsultaLoteAPI
    HttpClient --> ConsultaReciboAPI
```

### 1.1. Fluxo de envio e consulta (assíncrono)

```mermaid
sequenceDiagram
    participant App as Aplicacao
    participant Cli as ReinfClient
    participant Evt as EventoBase
    participant Sig as assinatura.py
    participant Lt as LoteBuilder
    participant Http as http_client.py
    participant Gov as EFD-Reinf

    App->>Evt: instanciar evento (ex. EventoR1000)
    Evt->>Evt: gerar Id (identificador.py)
    App->>Cli: montar_lote([evt1, evt2, ...])
    Cli->>BoasPraticas: validar precedencia e tamanho
    Cli->>Sig: assinar cada evento (enveloped, RSA-SHA256, C14N)
    Sig-->>Cli: XML assinado por evento
    Cli->>Lt: construir envelope do lote (1 unica declaracao XML)
    Lt-->>Cli: XML do lote assincrono
    Cli->>Http: enviar_lote(xml_lote)
    Http->>Gov: POST /recepcao/lotes (mTLS)
    Gov-->>Http: HTTP 201 + protocolo (cdResposta=1)
    Http-->>Cli: ProtocoloLote
    Cli->>Http: consultar_lote(numeroProtocolo)
    Http->>Gov: GET /consulta/lotes/{protocolo} (mTLS)
    Gov-->>Http: HTTP 200 + XML retorno (cdResposta=1/2/3)
    Http-->>Cli: RetornoLote (recibos e ocorrencias por evento)
```

---

## 2. Estrutura de diretórios final

```
python_efdreinf_api/
├── py_reinf/
│   ├── __init__.py                  # API pública do pacote
│   ├── config.py                    # Ambiente, URLs, limites (50 eventos, 54MB, etc.)
│   ├── exceptions.py                # Hierarquia de exceções
│   ├── certificado.py               # CertificadoA1 (carrega PFX/P12)
│   ├── http_client.py               # Sessao HTTP mTLS + retry/backoff + mapeamento de erros
│   ├── assinatura.py                # assinar_evento_xml() via signxml
│   ├── identificador.py             # gerar_id_evento()
│   ├── xml_utils.py                 # construção/otimização/serialização de XML
│   ├── envelope.py                  # IdeEvento, IdeContribuinte, EnvelopeEvento
│   ├── lote.py                      # LoteBuilder, RetornoLote, ProtocoloLote
│   ├── parsers.py                   # parsers de XML de retorno -> dataclasses
│   ├── boas_praticas.py             # precedência, fechamento, otimização, limites
│   ├── validadores/
│   │   ├── __init__.py
│   │   ├── processo_administrativo.py
│   │   ├── processo_judicial.py
│   │   └── inscricao.py             # CNPJ/CPF, regra da raiz de 8 posições
│   ├── eventos/
│   │   ├── __init__.py              # REGISTRY: codigo -> classe do evento
│   │   ├── base.py                  # EventoBase (abstract dataclass)
│   │   ├── categorias.py            # EventoCategoria (INICIAL, TABELA, PERIODICO, FECHAMENTO, EXCLUSAO)
│   │   ├── r1000.py  ... r9000.py   # 1 arquivo por tipo de evento (scaffold, ver Fase 6)
│   └── consulta_recibo/
│       ├── __init__.py
│       ├── endpoints.py             # tabela dos 20 endpoints (path, params, dataclass de resposta)
│       └── respostas.py             # PeriodoValidade, ReciboEvento, ReciboFechamento, ReciboR4099
│   └── cliente.py                   # ReinfClient (fachada de alto nível)
├── tests/
│   ├── conftest.py                  # fixtures: certificado de teste self-signed, XML de exemplo
│   ├── test_identificador.py
│   ├── test_validadores_processo.py
│   ├── test_assinatura.py
│   ├── test_envelope.py
│   ├── test_lote.py
│   ├── test_http_client.py          # com requests-mock / responses
│   ├── test_consulta_recibo.py
│   └── test_boas_praticas.py
├── examples/
│   ├── exemplo_envio_lote.py
│   ├── exemplo_consulta_lote.py
│   └── exemplo_consulta_recibo.py
├── docs/
│   └── FONTES_XSD.md                # onde obter os XSDs oficiais, checklist de preenchimento
├── setup.py
├── pyproject.toml                   # build backend (setuptools) + metadados de lint/test
├── requirements.txt
├── requirements-dev.txt
├── README.md
├── CHANGELOG.md
└── LICENSE
```

Remover integralmente: `py_bling/wrapper.py`, `py_bling/__init__.py`. Manter `LICENSE` (MIT, apenas
atualizar nome do titular se aplicável) e o padrão geral do `setup.py`.

---

## 3. Dependências

`requirements.txt`:

```
requests>=2.31
lxml>=5.2
signxml>=4.0
cryptography>=42.0
requests-pkcs12>=1.25
```

`requirements-dev.txt`:

```
pytest>=8.0
pytest-cov
requests-mock>=1.12
freezegun>=1.5
```

Justificativas:
- **lxml**: manipulação de XML fiel (necessário para `signxml`, C14N, e serialização compacta sem
  indentação — exigência da seção 7.4).
- **signxml**: implementação madura de XML-DSig (enveloped, C14N, RSA-SHA256) — decisão já validada.
- **cryptography**: parsing de PFX/P12 (extração de chave privada e certificado, checagem de validade).
- **requests-pkcs12**: adiciona um `Pkcs12Adapter` que permite montar mTLS diretamente com
  `pkcs12_data=bytes` (sem gravar arquivos temporários em disco) — decisão já validada (A1 apenas).
- **freezegun**: necessário para testar `identificador.py` de forma determinística (timestamp fixo).
- **requests-mock**: simular os códigos HTTP 201/404/405/413/415/422/429/495/496/500/503 sem depender
  da rede real.

---

## 4. `config.py` — Ambientes, URLs e limites

```python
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

# Limites do manual (secao 4 e 8.2)
MAX_EVENTOS_POR_LOTE = 50
MAX_TAMANHO_LOTE_BYTES = 54 * 1024 * 1024  # 54 MB
MAX_EVENTOS_PRODUCAO_RESTRITA_POR_TIPO = 1000  # secao 8.2

# Restricoes especificas de Producao Restrita (secao 8.1)
LIMITES_PRODUCAO_RESTRITA = {
    "R-2010": {"idePrestServ_max": 5, "nfs_max": 10},
    "R-2020": {"ideTomador_max": 5, "nfs_max": 10},
}

# Codigos de natureza juridica de Administracao Publica Direta Federal
# (excecao a regra da "raiz/base de 8 posicoes" do CNPJ em varios endpoints - secao 6.1)
NATUREZAS_JURIDICAS_ADM_PUBLICA_FEDERAL = {"101-5", "104-0", "107-4", "116-3", "134-1"}

NAMESPACE_BASE = "http://www.reinf.esocial.gov.br/schemas"
NAMESPACE_LOTE_ASSINCRONO = f"{NAMESPACE_BASE}/envioLoteEventosAssincrono/v1_00_00"
NAMESPACE_XMLDSIG = "http://www.w3.org/2000/09/xmldsig#"

SWAGGER_URLS_PRODUCAO_RESTRITA = {
    "recepcao": "https://pre-reinf.receita.economia.gov.br/recepcao/swagger/index.html",
    "consulta": "https://pre-reinf.receita.economia.gov.br/consulta/swagger/index.html",
}
```

**Regra crítica a implementar (seção 2.5, observação em `tpAmb`)**: o manual alerta explicitamente que
"não basta informar o código para encaminhar para o ambiente desejado... é necessário utilizar a URL
correspondente ao ambiente informado em `tpAmb`". Ou seja, existe risco real de o desenvolvedor
configurar `tpAmb=2` no XML mas enviar para a URL de produção (ou vice-versa). O `ReinfClient` deve:

1. Receber o `Ambiente` na construção (fonte única de verdade para a URL).
2. Validar, antes de assinar/enviar cada evento, que `evento.ide_evento.tp_amb == ambiente_do_cliente`.
3. Lançar `AmbienteInconsistenteError` se houver divergência — **nunca** enviar silenciosamente.

---

## 5. `exceptions.py` — Hierarquia de erros

```python
class ReinfError(Exception):
    """Erro base do py_reinf."""

class CertificadoError(ReinfError): ...
class CertificadoExpiradoError(CertificadoError): ...
class CertificadoInvalidoNaConexaoError(ReinfError): ...   # HTTP 495/496
class AssinaturaError(ReinfError): ...
class ValidacaoLocalError(ReinfError): ...                  # falhas de validacao antes do envio
class AmbienteInconsistenteError(ValidacaoLocalError): ...
class TamanhoLoteExcedidoError(ValidacaoLocalError): ...
class QuantidadeEventosExcedidaError(ValidacaoLocalError): ...
class PrecedenciaEventosError(ValidacaoLocalError): ...
class FechamentoEmLoteMistoError(ValidacaoLocalError): ...

# Erros de resposta HTTP (secoes 4.4, 5.2, 6.1)
class ReinfHttpError(ReinfError):
    def __init__(self, mensagem, status_code=None, corpo_resposta=None):
        ...
class MetodoNaoPermitidoError(ReinfHttpError): ...          # 405
class TamanhoMensagemExcedidoError(ReinfHttpError): ...     # 413
class MediaTypeInvalidoError(ReinfHttpError): ...           # 415
class LoteRejeitadoError(ReinfHttpError): ...                # 422 no envio
class ConsultaComOcorrenciasError(ReinfHttpError): ...       # 422 na consulta
class RateLimitError(ReinfHttpError): ...                    # 429
class LoteNaoEncontradoError(ReinfHttpError): ...             # 404
class EventoNaoEncontradoError(ReinfHttpError): ...           # 404 na consulta de recibo
class ErroInternoReinfError(ReinfHttpError): ...              # 500
class ServicoIndisponivelError(ReinfHttpError): ...           # 503
```

Mapeamento HTTP -> exceção centralizado em `http_client.py` (`_levantar_erro_http(response, contexto)`),
usando uma tabela `dict[int, type[ReinfHttpError]]` por contexto (envio, consulta lote, consulta
recibo), pois o mesmo código pode ter significado ligeiramente diferente conforme a seção do manual.

---

## 6. `certificado.py` — Certificado Digital A1

Requisitos do manual (seção 3.5, 3.6, 3.7):
- Tipo e-CNPJ, e-PJ, e-CPF ou e-PF, cadeia ICP-Brasil, série A, tipo A1 (arquivo) — A3 fora de escopo
  desta fase (documentar ponto de extensão).
- Verificar validade (não expirado, não revogado — revogação/LCR fica fora de escopo local, é validada
  pelo servidor da Receita; localmente validamos apenas a data).
- Usado tanto para mTLS quanto para assinatura XML (mesma chave/certificado).
- Cadeia de certificação na assinatura: **EndCertOnly** — incluir **apenas** o certificado do usuário
  final (`X509Certificate`), nunca a cadeia completa.

```python
from dataclasses import dataclass
from datetime import datetime, timezone
from cryptography.hazmat.primitives.serialization import pkcs12, Encoding, NoEncryption, PrivateFormat
from cryptography.x509 import Certificate
from .exceptions import CertificadoError, CertificadoExpiradoError

@dataclass
class CertificadoA1:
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
        if agora > self._certificado.not_valid_after_utc:
            raise CertificadoExpiradoError(
                f"Certificado expirado em {self._certificado.not_valid_after_utc.isoformat()}"
            )
        if agora < self._certificado.not_valid_before_utc:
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
        """Extrai o CNPJ/CPF do Subject do certificado e-CNPJ/e-CPF (padrao ICP-Brasil,
        OID 2.16.76.1.3.3 para CNPJ responsavel ou serial embutido). Implementar conforme
        padrao de certificados ICP-Brasil (ver ITI DOC-ICP-04/05). Usado para preencher
        automaticamente tpInsc/nrInsc quando nao informados explicitamente."""
        ...  # detalhar no momento da implementacao, com testes usando certificados de exemplo

    def validade_restante_dias(self) -> int:
        ...
```

Ponto de extensão para A3 (documentar, não implementar): interface abstrata `CertificadoBase` com
`cert_pem`, `key_pem`/`assinar_digest()` (para A3, a assinatura seria delegada ao token/HSM via PKCS#11,
sem exportar a chave privada). `CertificadoA1` implementa essa interface; um futuro `CertificadoA3`
implementaria o mesmo contrato usando `python-pkcs11`.

---

## 7. `http_client.py` — Cliente HTTP com mTLS

Responsabilidades:
- Montar `requests.Session` com `Pkcs12Adapter`/certificado extraído (usar `requests_pkcs12.Pkcs12Adapter`
  reconstruindo a partir do `CertificadoA1.pfx_bytes` + senha — mais simples e testado que compor um
  `SSLContext` manualmente).
- TLS 1.2+ obrigatório (seção 3.4.1) — configurar `ssl_protocol=ssl.PROTOCOL_TLS_CLIENT` ou similar,
  documentando que TLS 1.0/1.1 estão desabilitados no servidor desde 20/01/2023 (não é necessário forçar
  no cliente, mas vale um comentário/verificação).
- Reaproveitar conexão HTTPS persistente (HTTP/1.1 keep-alive) — `requests.Session` já faz isso por
  padrão; documentar que múltiplos envios devem reutilizar a mesma instância de `ReinfClient`.
- `Content-Type: application/xml`, encoding UTF-8, conforme seção 4.4.
- Validar tamanho da mensagem (< 54 MB) **antes** de enviar (evitar round-trip para erro 413).
- Retry com backoff para 429/500/503 (mensagens do manual dizem literalmente "aguarde alguns minutos"),
  configurável via `RetryConfig(max_tentativas=3, espera_inicial_s=5, fator_backoff=2.0)`. Erros 429 sem
  cabeçalho `Retry-After` -> usar backoff exponencial; se vier `Retry-After`, respeitar o valor do
  cabeçalho.
- Mapear cada combinação (contexto, status_code) para a exceção correta (tabela de `exceptions.py`).
- Parsear corpo de erro (XML) quando presente, anexando o texto às exceções para diagnóstico.
- **Logging** via `logging.getLogger("py_reinf")` em vez de `print()` (melhoria em relação ao padrão do
  `py_bling`), em nível `DEBUG` para request/response completos e `WARNING`/`ERROR` para falhas.

```python
import logging
import ssl
import requests
from requests_pkcs12 import Pkcs12Adapter
from dataclasses import dataclass
from .certificado import CertificadoA1
from .config import Ambiente
from .exceptions import ...

logger = logging.getLogger("py_reinf")

@dataclass
class RetryConfig:
    max_tentativas: int = 3
    espera_inicial_s: float = 5.0
    fator_backoff: float = 2.0
    codigos_retry: frozenset = frozenset({429, 500, 503})

class ReinfHttpClient:
    def __init__(self, certificado: CertificadoA1, ambiente: Ambiente,
                 retry_config: RetryConfig = None, timeout: float = 60.0):
        self.certificado = certificado
        self.ambiente = ambiente
        self.retry_config = retry_config or RetryConfig()
        self.timeout = timeout
        self._session = requests.Session()
        self._session.mount(
            "https://",
            Pkcs12Adapter(pkcs12_data=certificado.pfx_bytes, pkcs12_password=certificado.senha),
        )

    def post_xml(self, url: str, xml_bytes: bytes, contexto: str) -> requests.Response: ...
    def get(self, url: str, contexto: str) -> requests.Response: ...
    def _executar_com_retry(self, metodo_http, *args, contexto: str, **kwargs): ...
    def _levantar_erro_http(self, response, contexto: str): ...
```

Tabela de mapeamento HTTP -> exceção (a implementar em `_levantar_erro_http`, uma por `contexto`):

| Status | Envio de lote (4.4) | Consulta lote (5.2) | Consulta recibo (6.1) |
|---|---|---|---|
| 200 | – | OK (retorna corpo) | OK (retorna corpo) |
| 201 | OK (retorna corpo) | – | – |
| 404 | – | `LoteNaoEncontradoError` | `EventoNaoEncontradoError` |
| 405 | `MetodoNaoPermitidoError` | `MetodoNaoPermitidoError` | – |
| 413 | `TamanhoMensagemExcedidoError` | – | – |
| 415 | `MediaTypeInvalidoError` | – | – |
| 422 | `LoteRejeitadoError` | `ConsultaComOcorrenciasError` | `ConsultaComOcorrenciasError` |
| 429 | `RateLimitError` (retry) | `RateLimitError` (retry) | `RateLimitError` (retry) |
| 495/496 | `CertificadoInvalidoNaConexaoError` | idem | idem |
| 500 | `ErroInternoReinfError` (retry) | idem | idem |
| 503 | `ServicoIndisponivelError` (retry) | idem | idem |

---

## 8. `identificador.py` — Geração do ID do evento (seção 2.5)

Regra literal do manual: `ID` (prefixo fixo, 2 posições) + parte numérica de 34 posições:

- `T` (1 posição): tipo de inscrição — `1`=CNPJ, `2`=CPF.
- `NNNNNNNNNNNNNN` (14 posições): CNPJ ou CPF do empregador **completado com zeros à direita** (atenção:
  é padding à **direita**, não à esquerda — regra explícita e incomum do manual).
- `AAAAMMDD` (8 posições): data de geração do evento.
- `HHMMSS` (6 posições): hora de geração do evento.
- `QQQQQ` (5 posições): sequencial, **incrementado apenas quando há geração de múltiplos eventos no
  mesmo segundo** (mesma data/hora) para o mesmo contribuinte.

```python
import threading
from datetime import datetime
from collections import defaultdict

class GeradorIdEvento:
    """Gerador thread-safe de Id de evento conforme secao 2.5 do manual."""

    def __init__(self):
        self._lock = threading.Lock()
        self._ultimo_por_chave: dict[tuple[str, str, str], int] = defaultdict(int)

    def gerar(self, tp_insc: int, nr_insc: str, momento: datetime | None = None) -> str:
        momento = momento or datetime.now()
        aaammdd = momento.strftime("%Y%m%d")
        hhmmss = momento.strftime("%H%M%S")
        nr_insc_padded = nr_insc.ljust(14, "0")  # zeros a direita, conforme manual
        chave = (str(tp_insc), nr_insc_padded, aaammdd + hhmmss)

        with self._lock:
            self._ultimo_por_chave[chave] += 1
            sequencial = self._ultimo_por_chave[chave]
            if sequencial > 99999:
                raise ValueError("Mais de 99999 eventos gerados no mesmo segundo para o contribuinte.")

        return f"ID{tp_insc}{nr_insc_padded}{aaammdd}{hhmmss}{sequencial:05d}"
```

Observações de implementação:
- Validar `tp_insc in (1, 2)` e `nr_insc` numérico com até 14 dígitos antes de gerar.
- Expor uma instância singleton padrão em `identificador.py` (`gerador_padrao = GeradorIdEvento()`) e
  permitir injeção de um gerador customizado no `ReinfClient` (facilita testes com `freezegun`).
- Documentar explicitamente a seção 7.6 (comportamento sistêmico): uma vez iniciada a transmissão de um
  lote, o sistema **deve preservar o Id dos XMLs transmitidos** até obter uma resposta (processado ou
  não) — ou seja, o `LoteBuilder` não deve permitir mutação/reordenação de eventos após a montagem do
  lote ser finalizada (tornar o lote "congelado"/imutável após `build()`).

---

## 9. Validadores (seção 2.6 e 6.1)

### 9.1. `validadores/processo_administrativo.py`

Algoritmo literal do manual (módulo 11, pesos em progressão aritmética a partir de 2, da direita para a
esquerda):

```python
def _calcular_dv(digitos: str, peso_inicial: int) -> int:
    pesos = list(range(peso_inicial, peso_inicial + len(digitos)))
    total = sum(int(d) * p for d, p in zip(reversed(digitos), pesos))
    resto = total % 11
    return (11 - resto) % 10  # "despreza-se a casa da dezena" quando resto=0 -> 11 -> 1 (11%10)

def calcular_digitos_verificadores(numero_15_digitos: str) -> str:
    """Recebe os 15 digitos numericos do processo administrativo e retorna os 2 DV."""
    if not (numero_15_digitos.isdigit() and len(numero_15_digitos) == 15):
        raise ValueError("Numero de processo administrativo deve ter 15 digitos numericos.")
    d1 = _calcular_dv(numero_15_digitos, 2)
    d2 = _calcular_dv(numero_15_digitos + str(d1), 2)
    return f"{d1}{d2}"

def validar_processo_administrativo(numero_formatado: str) -> bool:
    """Valida numero no formato 00000.000000/0000-00 (17 digitos + 2 separadores)."""
    limpo = "".join(filter(str.isdigit, numero_formatado))
    if len(limpo) != 17:
        return False
    base, dv_informado = limpo[:15], limpo[15:]
    return calcular_digitos_verificadores(base) == dv_informado
```

**Validar com os dois exemplos literais do manual como casos de teste obrigatórios**:
- `35041.000387/2000` -> DV esperado `19` (35041000387200019)
- `04000.001412/2000` -> DV esperado `26` (04000001412200026)

### 9.2. `validadores/processo_judicial.py`

Algoritmo Módulo 97 Base 10 (ISO 7064), conforme Anexo VIII da Resolução CNJ 65/2008:

```python
def calcular_dv_judicial(numero_18_digitos: str) -> str:
    """numero_18_digitos = NNNNNNN (7) + AAAA (4) + J (1) + TR (2) + OOOO (4) = 18 digitos,
    sem os digitos verificadores."""
    if not (numero_18_digitos.isdigit() and len(numero_18_digitos) == 18):
        raise ValueError("Numero base do processo judicial deve ter 18 digitos numericos.")
    n = int(numero_18_digitos + "00")
    resto = n % 97
    dv = 98 - resto
    return f"{dv:02d}"

def validar_processo_judicial(numero_formatado: str) -> bool:
    """Formato NNNNNNN-DD.AAAA.J.TR.OOOO."""
    limpo = "".join(filter(str.isdigit, numero_formatado))
    if len(limpo) != 20:
        return False
    n_parte1, dv_informado, resto = limpo[:7], limpo[7:9], limpo[9:]
    ano, segmento_justica, tribunal, origem = resto[:4], resto[4], resto[5:7], resto[7:]

    # Regra adicional do manual: campo J (segmento de justica) nao pode ser 2,5,6,7,9
    if segmento_justica in {"2", "5", "6", "7", "9"}:
        return False

    base_18 = n_parte1 + ano + segmento_justica + tribunal + origem
    return calcular_dv_judicial(base_18) == dv_informado
```

Também implementar a fórmula de verificação final (item VI do manual) como função auxiliar
`verificar_processo_completo()` que recalcula o módulo 97 sobre o número completo (com DV) e confere se
o resultado é `1`.

### 9.3. `validadores/inscricao.py`

- `validar_cnpj(cnpj: str) -> bool` e `validar_cpf(cpf: str) -> bool`: algoritmos padrão (módulo 11)
  amplamente conhecidos e documentados publicamente — **não fazem parte do manual da EFD-Reinf**, mas
  são necessários para uso interno/validação de parâmetros. Documentar essa origem no docstring.
- `resolver_nr_insc_consulta(cnpj_completo: str, natureza_juridica: str | None) -> str`: implementa a
  regra repetida em praticamente todos os 20 endpoints de consulta de recibo (seção 6.1): retornar a
  raiz/base de 8 posições do CNPJ, **exceto** se `natureza_juridica` estiver em
  `NATUREZAS_JURIDICAS_ADM_PUBLICA_FEDERAL` (101-5, 104-0, 107-4, 116-3, 134-1), caso em que retorna o
  CNPJ completo (14 posições).

---

## 10. `assinatura.py` — Assinatura Digital XML (seção 3.7)

Requisitos exatos do manual a codificar:

| Item do manual | Configuração no `signxml` |
|---|---|
| Enveloped signature | `method=signxml.methods.enveloped` (padrão) |
| RSA-SHA256 | `signature_algorithm=SignatureMethod.RSA_SHA256` |
| SHA-256 digest | `digest_algorithm=DigestAlgorithm.SHA256` |
| C14N (`REC-xml-c14n-20010315`) | `c14n_algorithm=CanonicalizationMethod.CANONICAL_XML_1_0` (**não** usar C14N exclusivo, que é o padrão mais comum em outras integrações — o manual pede o C14N "clássico") |
| Enveloped transform | incluído automaticamente pelo `signxml` no enveloped signing |
| EndCertOnly (apenas certificado do usuário final) | passar somente `cert=certificado.cert_pem` (não incluir cadeia) |
| `X509Certificate` apenas, sem dados individualizados do assinante | comportamento padrão do `signxml` ao passar só `cert` |
| Base64 | comportamento padrão do XML-DSig/`signxml` |

```python
from lxml import etree
from signxml import XMLSigner, SignatureMethod, DigestAlgorithm, CanonicalizationMethod
from .certificado import CertificadoA1
from .exceptions import AssinaturaError

def assinar_evento_xml(xml_element: etree._Element, certificado: CertificadoA1) -> etree._Element:
    signer = XMLSigner(
        signature_algorithm=SignatureMethod.RSA_SHA256,
        digest_algorithm=DigestAlgorithm.SHA256,
        c14n_algorithm=CanonicalizationMethod.CANONICAL_XML_1_0,
    )
    try:
        return signer.sign(xml_element, key=certificado.key_pem, cert=certificado.cert_pem)
    except Exception as exc:
        raise AssinaturaError(f"Falha ao assinar evento: {exc}") from exc
```

Detalhe de namespace da assinatura (seção 3.2): a tag `<Signature>` deve declarar seu próprio namespace
`xmlns="http://www.w3.org/2000/09/xmldsig#"` — comportamento padrão do `signxml` (usa o prefixo `ds` ou
sem prefixo dependendo da configuração; **testar explicitamente** que o XML gerado bate com o exemplo do
manual, ajustando `signxml`'s namespace map se necessário para não usar prefixo `ds:` e sim namespace
default, replicando o exemplo:

```xml
<Reinf xmlns="http://www.reinf.esocial.gov.br/schemas/[NOME_DO_EVENTO]/[VERSAO]">
  <!-- Xml do Evento -->
  <Signature xmlns="http://www.w3.org/2000/09/xmldsig#">
    <.../>
  </Signature>
</Reinf>
```

Se o `signxml` não permitir remover o prefixo `ds:` facilmente, implementar um pós-processamento com
`lxml` que reescreve os prefixos de namespace do bloco `<Signature>` para namespace default, com um
teste de regressão comparando contra este exemplo textual do manual.

Também implementar `verificar_assinatura(xml_bytes, cert_pem) -> bool` (usando `XMLVerifier`) para uso em
testes/QA antes do envio real.

---

## 11. `envelope.py` — Envelope genérico do evento (seção 2.5)

Estrutura comum a **todos** os eventos, conforme a imagem/tabela da seção 2.5:

```
<REINF xmlns="http://www.reinf.esocial.gov.br/schemas/{nome_evento}/{versao}">
  <evt{NomeEvento} Id="{id_evento}">
    <ideEvento>
      <tpAmb>1|2</tpAmb>
      <procEmi>1|2</procEmi>
      <verProc>{texto livre, versao do app}</verProc>
    </ideEvento>
    <ideContri>
      <tpInsc>1|2</tpInsc>
      <nrInsc>{cnpj ou cpf}</nrInsc>
    </ideContri>
    <info{NomeEspecifico}>
      <!-- conteudo de negocio especifico do evento - fora do escopo deste manual -->
    </info{NomeEspecifico}>
    <Signature xmlns="http://www.w3.org/2000/09/xmldsig#">...</Signature>
  </evt{NomeEvento}>
</REINF>
```

```python
from dataclasses import dataclass
from lxml import etree
from .config import NAMESPACE_BASE, Ambiente

@dataclass
class IdeEvento:
    tp_amb: Ambiente
    proc_emi: int  # 1=Aplicativo do contribuinte, 2=Aplicativo governamental
    ver_proc: str  # versao do app emissor; ou sentinela "RemoverContribuinte" (secao 8.5)

@dataclass
class IdeContribuinte:
    tp_insc: int  # 1=CNPJ, 2=CPF
    nr_insc: str

class EnvelopeEvento:
    """Monta o elemento XML raiz REINF > evt{Nome} > ideEvento/ideContri/info{Nome} comum
    a todos os eventos. As subclasses de EventoBase fornecem nome_evento, versao_leiaute,
    tag_evento (evt...), tag_info (info...) e o metodo que monta o conteudo de info{Nome}."""

    def montar(self, evento: "EventoBase") -> etree._Element:
        namespace = f"{NAMESPACE_BASE}/{evento.nome_evento}/{evento.versao_leiaute}"
        raiz = etree.Element("REINF", nsmap={None: namespace})
        evt = etree.SubElement(raiz, evento.tag_evento, Id=evento.id_evento)

        ide_evento = etree.SubElement(evt, "ideEvento")
        _add_texto(ide_evento, "tpAmb", int(evento.ide_evento.tp_amb), obrigatorio=True)
        _add_texto(ide_evento, "procEmi", evento.ide_evento.proc_emi, obrigatorio=True)
        _add_texto(ide_evento, "verProc", evento.ide_evento.ver_proc, obrigatorio=True)

        ide_contri = etree.SubElement(evt, "ideContri")
        _add_texto(ide_contri, "tpInsc", evento.ide_contri.tp_insc, obrigatorio=True)
        _add_texto(ide_contri, "nrInsc", evento.ide_contri.nr_insc, obrigatorio=True)

        info = etree.SubElement(evt, evento.tag_info)
        evento.montar_conteudo_especifico(info)  # implementado por cada subclasse

        return raiz
```

Função utilitária central de otimização (seção 7.4), usada por **todo** o pacote:

```python
def _add_texto(pai: etree._Element, tag: str, valor, obrigatorio: bool = False):
    """So adiciona a tag se valor nao for None (campos opcionais vazios sao OMITIDOS,
    conforme secao 7.4). Campos obrigatorios sao sempre adicionados, mesmo com valor
    zero/vazio. Nunca adiciona zeros a esquerda alem do que o proprio valor formatado ja
    tiver, nao adiciona espacos, e nao usa pretty-print em nenhuma etapa de serializacao."""
    if valor is None and not obrigatorio:
        return None
    elemento = etree.SubElement(pai, tag)
    elemento.text = str(valor) if valor is not None else ""
    return elemento
```

Serialização final (usada por `lote.py` e testes): **sempre** `etree.tostring(elemento,
xml_declaration=False, encoding="UTF-8")` — sem `pretty_print=True` (seção 7.4: "não incluir caracteres
de formatação") e sem comentários/anotações (nunca usar `etree.Comment` em nenhum builder).

---

## 12. `eventos/` — Arquitetura de eventos tipados

### 12.1. `eventos/categorias.py`

```python
from enum import IntEnum

class EventoCategoria(IntEnum):
    """Usado para impor a ordem de precedencia da secao 7.1 e a separacao de lote da 7.2."""
    INICIAL = 0       # ex.: R-1000
    TABELA = 1        # ex.: R-1050, R-1070
    PERIODICO = 2     # ex.: R-2010, R-2020, R-2030, R-2040, R-2050, R-2055, R-2060, R-3010,
                       #      R-4010, R-4020, R-4040, R-4080
    FECHAMENTO = 3     # ex.: R-2098, R-2099, R-4099
    EXCLUSAO = 4        # eventos de exclusao (fora do escopo deste manual, mas categoria reservada)
```

### 12.2. `eventos/base.py`

```python
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from lxml import etree
from ..envelope import IdeEvento, IdeContribuinte, EnvelopeEvento
from ..identificador import gerador_padrao
from .categorias import EventoCategoria

@dataclass
class EventoBase(ABC):
    ide_evento: IdeEvento
    ide_contri: IdeContribuinte
    id_evento: str = field(default=None)

    # Atributos de classe que cada evento concreto deve sobrescrever:
    codigo: str = None            # ex.: "R-1000"
    nome_evento: str = None       # ex.: "evtInfoContribuinte" (nome usado no namespace)
    versao_leiaute: str = None    # ex.: "v1_05_01" -- CONFIRMAR NO XSD OFICIAL (Fase 6)
    tag_evento: str = None        # ex.: "evtInfoContribuinte"
    tag_info: str = None          # ex.: "infoContri" -- CONFIRMAR NO XSD OFICIAL (Fase 6)
    categoria: EventoCategoria = None

    def __post_init__(self):
        if self.id_evento is None:
            self.id_evento = gerador_padrao.gerar(self.ide_contri.tp_insc, self.ide_contri.nr_insc)

    @abstractmethod
    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        """Cada evento concreto implementa o preenchimento de info{Nome} com seus campos
        de negocio. DEVE usar envelope._add_texto para respeitar a otimizacao da secao 7.4."""
        raise NotImplementedError

    def montar_xml(self) -> etree._Element:
        return EnvelopeEvento().montar(self)

    def serializar(self) -> bytes:
        return etree.tostring(self.montar_xml(), xml_declaration=False, encoding="UTF-8")
```

### 12.3. `eventos/__init__.py` — registro de eventos

```python
REGISTRY: dict[str, type["EventoBase"]] = {}

def registrar(codigo: str):
    def decorator(classe):
        REGISTRY[codigo] = classe
        return classe
    return decorator
```

### 12.4. Scaffold de cada evento (exemplo `eventos/r1000.py`)

```python
from dataclasses import dataclass
from lxml import etree
from .base import EventoBase
from .categorias import EventoCategoria
from . import registrar
from ..envelope import _add_texto

@registrar("R-1000")
@dataclass
class EventoR1000(EventoBase):
    """R-1000 - Informacoes do Contribuinte.

    ATENCAO (ver Fase 6 do PLANO_IMPLEMENTACAO.md): o leiaute completo deste evento (todos
    os campos de infoContri, grupos de contato, softwareHouse, incFinanceira, etc.) NAO
    esta descrito no Manual de Orientacao do Desenvolvedor (fonte usada neste projeto).
    Apenas o campo `class_trib` e confirmado literalmente pelo manual (secao 8.5, uso
    especial para "Limpar base de dados para o contribuinte informado" em Producao
    Restrita). Os demais campos DEVEM ser adicionados somente apos consulta ao XSD oficial
    evtInfoContribuinte-vX_Y_Z.xsd (ver docs/FONTES_XSD.md).
    """

    codigo = "R-1000"
    nome_evento = "evtInfoContribuinte"
    versao_leiaute = "v1_05_01"  # CONFIRMAR no XSD oficial vigente antes de usar em producao
    tag_evento = "evtInfoContribuinte"
    tag_info = "infoContri"  # CONFIRMAR nome exato no XSD oficial
    categoria = EventoCategoria.INICIAL

    class_trib: str | None = None  # confirmado pelo manual, secao 8.5

    # TODO(Fase 6): adicionar campos oficiais de infoContri/idePeriodo/infoCadastro/etc.
    # a partir do XSD oficial. NAO adivinhar nomes de campo.

    def montar_conteudo_especifico(self, elemento_info: etree._Element) -> None:
        _add_texto(elemento_info, "classTrib", self.class_trib, obrigatorio=False)
        # TODO(Fase 6): demais campos

    @classmethod
    def para_limpar_base_producao_restrita(cls, tp_insc: int, nr_insc: str) -> "EventoR1000":
        """Helper para a secao 8.5: monta o evento especial de exclusao de todos os dados
        do contribuinte em Producao Restrita/Homologacao."""
        from ..envelope import IdeEvento, IdeContribuinte
        from ..config import Ambiente
        return cls(
            ide_evento=IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1,
                                  ver_proc="RemoverContribuinte"),
            ide_contri=IdeContribuinte(tp_insc=tp_insc, nr_insc=nr_insc),
            class_trib="00",
        )
```

Repetir o mesmo padrão de scaffold (dataclass + `@registrar` + docstring de aviso + `TODO(Fase 6)`) para
**todos** os códigos de evento citados no manual, com `codigo`, `categoria` e (quando o manual permitir
inferir) `nome_evento`/`tag_info` já corretos por convenção de nomenclatura oficial conhecida:

| Código | Categoria | Observação |
|---|---|---|
| R-1000 | INICIAL | `classTrib` confirmado (seção 8.5) |
| R-1050 | TABELA | endpoint de consulta 100% especificado (seção 6.1) |
| R-1070 | TABELA | endpoint de consulta 100% especificado (seção 6.1) |
| R-2010 | PERIODICO | limites de Produção Restrita confirmados (seção 8.1) |
| R-2020 | PERIODICO | limites de Produção Restrita confirmados (seção 8.1) |
| R-2030 | PERIODICO | |
| R-2040 | PERIODICO | |
| R-2050 | PERIODICO | |
| R-2055 | PERIODICO | |
| R-2060 | PERIODICO | |
| R-2098 | FECHAMENTO | fechamento mensal (nome inferido por convenção; confirmar no XSD) |
| R-2099 | FECHAMENTO | fechamento dos eventos periódicos, citado extensamente (seções 6.1, 7.2, 7.3) |
| R-3010 | PERIODICO | |
| R-4010 | PERIODICO | dois formatos de consulta (com/sem CPF do beneficiário) |
| R-4020 | PERIODICO | dois formatos de consulta (com/sem CNPJ do beneficiário) |
| R-4040 | PERIODICO | |
| R-4080 | PERIODICO | |
| R-4099 | FECHAMENTO | fechamento da família R-4000, `situacaoEvento` reduzida a {1, 5} |

Não inventar/criar arquivos para outros códigos (R-1200, R-1250, R-1300, R-9000 etc.) que não são sequer
mencionados neste manual — isso ficaria totalmente sem lastro na fonte analisada. Se o usuário quiser
cobertura completa da família R, isso deve ser um passo posterior com o manual de leiautes correto como
fonte.

---

## 13. `lote.py` — Envio de Lote Assíncrono (capítulo 4)

```python
from dataclasses import dataclass, field
from lxml import etree
from .config import NAMESPACE_LOTE_ASSINCRONO, MAX_EVENTOS_POR_LOTE, MAX_TAMANHO_LOTE_BYTES
from .eventos.base import EventoBase
from .exceptions import (QuantidadeEventosExcedidaError, TamanhoLoteExcedidoError,
                          PrecedenciaEventosError, FechamentoEmLoteMistoError)
from .eventos.categorias import EventoCategoria

class LoteBuilder:
    def __init__(self, eventos: list[EventoBase], respeitar_precedencia: bool = True):
        if len(eventos) > MAX_EVENTOS_POR_LOTE:
            raise QuantidadeEventosExcedidaError(
                f"Lote com {len(eventos)} eventos excede o maximo de {MAX_EVENTOS_POR_LOTE} "
                "(secao 4)."
            )
        if any(e.categoria == EventoCategoria.FECHAMENTO for e in eventos) and len(eventos) > 1:
            raise FechamentoEmLoteMistoError(
                "Eventos de fechamento devem ser enviados em lote separado, somente apos a "
                "confirmacao de recibo de todos os eventos periodicos (secao 7.2)."
            )
        self._eventos = (
            sorted(eventos, key=lambda e: e.categoria) if respeitar_precedencia else list(eventos)
        )

    def construir_xml_assinado(self, assinar_fn) -> bytes:
        """assinar_fn: Callable[[etree._Element], etree._Element] (normalmente
        functools.partial(assinar_evento_xml, certificado=cert))."""
        raiz_lote = etree.Element("Reinf", nsmap={None: NAMESPACE_LOTE_ASSINCRONO})
        # NOTA (ver Fase 6 / docs/FONTES_XSD.md): a estrutura interna completa do envelope do
        # lote (nomes exatos dos elementos que agrupam os eventos, eventuais metadados de
        # lote como idEnvioLote) NAO esta detalhada neste manual alem do namespace da secao
        # 4.3. A convencao abaixo segue o padrao usual de lotes eSocial/SPED (elemento
        # <loteEventos> contendo N elementos <evento> com o Id do evento, cada um envolvendo
        # o XML assinado do evento) e DEVE ser validada contra o XSD oficial
        # envioLoteEventosAssincrono-v1_00_00.xsd antes do uso em producao.
        lote_eventos = etree.SubElement(raiz_lote, "loteEventos")
        for evento in self._eventos:
            xml_assinado = assinar_fn(evento.montar_xml())
            evento_wrapper = etree.SubElement(lote_eventos, "evento", Id=evento.id_evento)
            evento_wrapper.append(xml_assinado)

        corpo = etree.tostring(raiz_lote, xml_declaration=False, encoding="UTF-8")
        xml_final = b'<?xml version="1.0" encoding="UTF-8"?>' + corpo  # unica declaracao (secao 3.1)

        if len(xml_final) > MAX_TAMANHO_LOTE_BYTES:
            raise TamanhoLoteExcedidoError(
                f"Lote com {len(xml_final)} bytes excede o maximo de {MAX_TAMANHO_LOTE_BYTES} "
                "bytes (54 MB, secao 4.4)."
            )
        return xml_final
```

`ProtocoloLote` e `RetornoLote` (dataclasses de parse da resposta) em `parsers.py`:

```python
from dataclasses import dataclass
from enum import IntEnum

class CdRespostaLote(IntEnum):
    EM_PROCESSAMENTO = 1
    PROCESSADO_SUCESSO = 2
    PROCESSADO_COM_OCORRENCIAS = 3
    REJEITADO_ENVIO = 7
    CONSULTA_COM_OCORRENCIAS = 8
    LOTE_NAO_ENCONTRADO = 9
    ERRO_INTERNO = 99

@dataclass
class ProtocoloLote:
    numero_protocolo: str
    cd_resposta: CdRespostaLote
    xml_bruto: bytes

@dataclass
class OcorrenciaEvento:
    codigo: str
    descricao: str
    tipo: str | None = None
    localizacao: str | None = None

@dataclass
class RetornoEventoLote:
    id_evento: str
    nr_recibo: str | None
    ocorrencias: list[OcorrenciaEvento]

@dataclass
class RetornoLote:
    numero_protocolo: str
    cd_resposta: CdRespostaLote
    eventos: list[RetornoEventoLote]
    xml_bruto: bytes
```

`parsers.py` deve implementar `parse_protocolo_lote(xml_bytes) -> ProtocoloLote` e
`parse_retorno_lote(xml_bytes) -> RetornoLote`, usando `lxml.etree.fromstring` com
`XPath`/namespaces dinâmicos (o namespace de retorno pode variar por versão do schema
`retornoLoteEventosAssincrono-vX_Y_Z.xsd`). Documentar que os nomes exatos das tags de retorno
(`cdResposta`, `nrRecibo`, ocorrências) devem ser confirmados contra esse XSD (não incluído no manual
analisado, apenas referenciado pelo nome/versão).

---

## 14. `cliente.py` — `ReinfClient` (fachada de alto nível)

```python
class ReinfClient:
    def __init__(self, certificado: CertificadoA1, ambiente: Ambiente,
                 retry_config: RetryConfig = None, timeout: float = 60.0):
        self.certificado = certificado
        self.ambiente = ambiente
        self._http = ReinfHttpClient(certificado, ambiente, retry_config, timeout)

    # --- Envio e consulta de lote (capitulos 4 e 5) ---
    def montar_lote(self, eventos: list[EventoBase]) -> bytes:
        self._validar_ambiente_consistente(eventos)
        assinar_fn = functools.partial(assinar_evento_xml, certificado=self.certificado)
        return LoteBuilder(eventos).construir_xml_assinado(assinar_fn)

    def enviar_lote(self, xml_lote: bytes) -> ProtocoloLote: ...
    def consultar_lote(self, numero_protocolo: str) -> RetornoLote: ...
    def aguardar_processamento(self, numero_protocolo: str, intervalo_s=10, timeout_s=120) -> RetornoLote:
        """Faz polling da consulta de lote ate sair de EM_PROCESSAMENTO ou estourar timeout.
        Respeita a secao 5.3 (uso abusivo/rate limiting) usando um intervalo minimo seguro."""
        ...

    # --- Consulta de recibo de evento (20 endpoints, secao 6.1) ---
    def consultar_recibo_r1000(self, tp_insc: int, nr_insc: str) -> list[PeriodoValidade]: ...
    def consultar_recibo_r1050(self, tp_insc: int, nr_insc: str) -> list[PeriodoValidadeR1050]: ...
    def consultar_recibo_r1070(self, tp_insc: int, nr_insc: str) -> list[PeriodoValidadeR1070]: ...
    def consultar_recibo_r2010(self, tp_insc, nr_insc, per_apur, tp_insc_estab, nr_insc_estab,
                                cnpj_prestador) -> list[ReciboEvento]: ...
    def consultar_recibo_r2020(self, tp_insc, nr_insc, per_apur, nr_insc_estab_prest,
                                tp_insc_tomador, nr_insc_tomador) -> list[ReciboEvento]: ...
    def consultar_recibo_r2030(self, tp_insc, nr_insc, per_apur, nr_insc_estab) -> list[ReciboEvento]: ...
    def consultar_recibo_r2040(self, tp_insc, nr_insc, per_apur, nr_insc_estab) -> list[ReciboEvento]: ...
    def consultar_recibo_r2050(self, tp_insc, nr_insc, per_apur, nr_insc_estab) -> list[ReciboEvento]: ...
    def consultar_recibo_r2055(self, tp_insc, nr_insc, per_apur, tp_insc_adq, nr_insc_adq,
                                tp_insc_prod, nr_insc_prod) -> list[ReciboEvento]: ...
    def consultar_recibo_r2060(self, tp_insc, nr_insc, per_apur, tp_insc_estab,
                                nr_insc_estab) -> list[ReciboEvento]: ...
    def consultar_recibo_r2098(self, tp_insc, nr_insc, per_apur) -> list[ReciboEvento]: ...
    def consultar_recibo_r2099(self, tp_insc, nr_insc, per_apur) -> list[ReciboFechamento]: ...
    def consultar_recibo_r3010(self, tp_insc, nr_insc, dt_apur, nr_insc_estabelecimento) -> list[ReciboEvento]: ...
    def consultar_recibo_r4010(self, tp_insc, nr_insc, per_apur, tp_insc_estab, nr_insc_estab,
                                cpf_benef: str | None = None) -> list[ReciboEvento]:
        """Se cpf_benef for None, usa o endpoint /R4010/semCpfBeneficiario/... automaticamente."""
    def consultar_recibo_r4020(self, tp_insc, nr_insc, per_apur, tp_insc_estab, nr_insc_estab,
                                cnpj_benef: str | None = None) -> list[ReciboEvento]:
        """Se cnpj_benef for None, usa o endpoint /R4020/semCnpjBeneficiario/... automaticamente."""
    def consultar_recibo_r4040(self, tp_insc, nr_insc, per_apur, tp_insc_estab,
                                nr_insc_estab) -> list[ReciboEvento]: ...
    def consultar_recibo_r4080(self, tp_insc, nr_insc, per_apur, tp_insc_estab, nr_insc_estab,
                                cnpj_fonte) -> list[ReciboEvento]: ...
    def consultar_recibo_r4099(self, tp_insc, nr_insc, per_apur) -> list[ReciboR4099]: ...

    # --- Producao Restrita (capitulo 8) ---
    def limpar_base_producao_restrita(self, tp_insc: int, nr_insc: str) -> ProtocoloLote:
        """So funciona se self.ambiente == Ambiente.PRODUCAO_RESTRITA; monta e envia o
        R-1000 especial da secao 8.5."""

    def _validar_ambiente_consistente(self, eventos: list[EventoBase]):
        for evento in eventos:
            if evento.ide_evento.tp_amb != self.ambiente:
                raise AmbienteInconsistenteError(
                    f"Evento {evento.id_evento} tem tpAmb={evento.ide_evento.tp_amb} mas o "
                    f"cliente esta configurado para {self.ambiente}. O manual exige que a URL "
                    "de destino corresponda exatamente ao tpAmb do evento (secao 2.5)."
                )
```

### 14.1. `consulta_recibo/endpoints.py` — tabela central dos 20 endpoints

Implementar como dados declarativos, evitando duplicação nos 20 métodos acima (cada método de
`ReinfClient` apenas monta os parâmetros e delega para um executor genérico):

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class EndpointReciboEvento:
    codigo: str
    template_path: str           # ex.: "/R2010/{tp_insc}/{nr_insc}/{per_apur}/{tp_insc_estab}/{nr_insc_estab}/{cnpj_prestador}"
    parametros_obrigatorios: tuple[str, ...]
    dataclass_resposta: type

ENDPOINTS: dict[str, EndpointReciboEvento] = {
    "R-1000": EndpointReciboEvento("R-1000", "/R1000/{tp_insc}/{nr_insc}",
                                    ("tp_insc", "nr_insc"), PeriodoValidade),
    "R-1050": EndpointReciboEvento("R-1050", "/R1050/{tp_insc}/{nr_insc}",
                                    ("tp_insc", "nr_insc"), PeriodoValidadeR1050),
    "R-1070": EndpointReciboEvento("R-1070", "/R1070/{tp_insc}/{nr_insc}",
                                    ("tp_insc", "nr_insc"), PeriodoValidadeR1070),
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
    "R-2030": EndpointReciboEvento("R-2030", "/R2030/{tp_insc}/{nr_insc}/{per_apur}/{nr_insc_estab}",
                                    ("tp_insc", "nr_insc", "per_apur", "nr_insc_estab"), ReciboEvento),
    "R-2040": EndpointReciboEvento("R-2040", "/R2040/{tp_insc}/{nr_insc}/{per_apur}/{nr_insc_estab}",
                                    ("tp_insc", "nr_insc", "per_apur", "nr_insc_estab"), ReciboEvento),
    "R-2050": EndpointReciboEvento("R-2050", "/R2050/{tp_insc}/{nr_insc}/{per_apur}/{nr_insc_estab}",
                                    ("tp_insc", "nr_insc", "per_apur", "nr_insc_estab"), ReciboEvento),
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
    "R-2098": EndpointReciboEvento("R-2098", "/R2098/{tp_insc}/{nr_insc}/{per_apur}",
                                    ("tp_insc", "nr_insc", "per_apur"), ReciboEvento),
    "R-2099": EndpointReciboEvento("R-2099", "/R2099/{tp_insc}/{nr_insc}/{per_apur}",
                                    ("tp_insc", "nr_insc", "per_apur"), ReciboFechamento),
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
    "R-4099": EndpointReciboEvento("R-4099", "/R4099/{tp_insc}/{nr_insc}/{per_apur}",
                                    ("tp_insc", "nr_insc", "per_apur"), ReciboR4099),
}
```

`ReinfClient._consultar_recibo_generico(chave_endpoint, **kwargs)` faz: validação de `per_apur`
(regex `^\d{4}-\d{2}$`), validação de `tp_insc`/`nr_insc` via `validadores.inscricao`, formata a URL,
executa GET via `ReinfHttpClient`, mapeia 200->parse, 404->`EventoNaoEncontradoError` (retorna lista
vazia é uma opção de API alternativa — **decisão de design**: **lançar exceção específica** apenas
quando fizer sentido, mas por ergonomia recomenda-se **retornar lista vazia em 404** já que o manual
diz que 404 pode significar "não foram encontradas informações... que atendessem aos parâmetros" — não
é necessariamente um erro do chamador. Documentar essa escolha claramente no docstring de cada método.

### 14.2. `consulta_recibo/respostas.py`

```python
from dataclasses import dataclass
from enum import IntEnum

class SituacaoEvento(IntEnum):
    ATIVO = 1
    RETIFICADO = 2
    EXCLUIDO = 3
    EM_PROCESSAMENTO = 4   # apenas R-2099
    RECUSADO = 5            # R-2099 e R-4099

class AplicacaoRecepcao(IntEnum):
    WEBSERVICE_LOTE_SINCRONO = 1
    PORTAL_WEB = 2
    API_LOTE_ASSINCRONO = 3

@dataclass
class PeriodoValidade:          # R-1000
    ini_valid: str               # AAAA-MM
    fim_valid: str | None        # AAAA-MM ou None

@dataclass
class PeriodoValidadeR1050(PeriodoValidade):
    tp_ent_lig: int               # 1..4
    cnpj_lig: str

@dataclass
class PeriodoValidadeR1070(PeriodoValidade):
    tp_proc: int                  # 1=Administrativo, 2=Judicial
    nr_proc: str

@dataclass
class ReciboEvento:              # R-2010 ... R-4080
    data_hora_recepcao: str       # AAAAMMDDHHMMSS
    nr_recibo: str
    id_evento: str
    situacao_evento: SituacaoEvento
    aplicacao_recepcao: AplicacaoRecepcao

@dataclass
class ReciboFechamento:          # R-2099
    data_hora_recepcao: str
    nr_protocolo: str
    nr_recibo: str | None         # so preenchido se situacao == ATIVO
    id_evento: str
    situacao_evento: SituacaoEvento  # 1, 4 ou 5
    aplicacao_recepcao: AplicacaoRecepcao

@dataclass
class ReciboR4099:               # R-4099
    data_hora_recepcao: str
    nr_recibo: str
    id_evento: str
    situacao_evento: SituacaoEvento  # apenas 1 ou 5
    aplicacao_recepcao: AplicacaoRecepcao
```

Implementar `parsers.py: parse_lista_recibos(xml_bytes, dataclass_resposta) -> list[...]` genérico via
XPath, iterando sobre o(s) grupo(s) repetidos do XML de retorno.

---

## 15. `boas_praticas.py` — Seção 7 do manual mapeada em código

| Recomendação do manual | Implementação |
|---|---|
| 7.1 Respeitar ordem de precedência | `LoteBuilder` ordena por `EventoCategoria` antes de montar o lote (padrão ligável/desligável via `respeitar_precedencia`) |
| 7.2 Enviar fechamento em lote separado, só após recibo dos periódicos confirmado | `LoteBuilder` levanta `FechamentoEmLoteMistoError` se houver mais de 1 evento e algum for `FECHAMENTO`. Documentar no docstring do `ReinfClient.enviar_lote` que o chamador deve confirmar recibos antes de montar o lote de fechamento |
| 7.3 Evitar envio durante processamento do fechamento | Documentar como responsabilidade do chamador (não há como o cliente "saber" isso sem consultar antes); fornecer `ReinfClient.aguardar_processamento()` como ferramenta para orquestrar isso corretamente |
| 7.4 Otimização de arquivo (sem tags vazias, sem zeros/espaços supérfluos, sem comentários/anotações, sem formatação) | Implementado centralmente em `envelope._add_texto` + serialização sem `pretty_print` em todo o pacote; nunca usar `etree.Comment` |
| 7.5 Validação de schema antes do envio | `ReinfClient` deve expor um ponto de extensão `validador_xsd: Callable[[bytes], None] | None` (usando `lxml.etree.XMLSchema`) para o usuário plugar os XSDs oficiais localmente e validar antes do envio; documentar isso no README como recomendação forte |
| 7.6 Preservar o Id do evento até resposta final | `EventoBase` congela `id_evento` na criação (não há setter); `LoteBuilder` não permite remontagem de um lote já construído (imutabilidade após `construir_xml_assinado`) |
| 8.5 Limpar base em Produção Restrita | `ReinfClient.limpar_base_producao_restrita()` |
| 8.1/8.2 Limites de Produção Restrita | `config.LIMITES_PRODUCAO_RESTRITA` e `config.MAX_EVENTOS_PRODUCAO_RESTRITA_POR_TIPO`; opcionalmente, um `ContadorEventosProducaoRestrita` auxiliar (em memória, por processo) que avisa quando o total enviado por tipo se aproxima de 1000 |
| 5.3 Uso abusivo / rate limiting | `ReinfHttpClient` já trata 429 com backoff; `aguardar_processamento` usa intervalo mínimo seguro (>= 10s) configurável, nunca fazendo polling agressivo |

---

## 16. Testes (`tests/`)

- `test_identificador.py`: usar `freezegun.freeze_time` para gerar IDs determinísticos; testar
  incremento do sequencial `QQQQQ` ao gerar 2+ eventos no mesmo segundo; testar padding à direita do
  `nrInsc`.
- `test_validadores_processo.py`: **obrigatório** usar os dois exemplos literais do manual
  (`35041.000387/2000-19` e `04000.001412/2000-26`) como casos de teste de
  `processo_administrativo.py`. Para `processo_judicial.py`, gerar um número válido conhecido
  publicamente (ex.: qualquer número de processo CNJ real, formato `NNNNNNN-DD.AAAA.J.TR.OOOO`) e testar
  a rejeição do segmento de justiça `J in {2,5,6,7,9}`.
- `test_assinatura.py`: gerar um certificado autoassinado de teste em memória com `cryptography`
  (`rsa.generate_private_key` + `x509.CertificateBuilder`) — **não usar certificado ICP-Brasil real em
  testes**; assinar um XML de exemplo e verificar com `XMLVerifier`; conferir que o `Signature` fica sem
  prefixo de namespace (bater com o exemplo textual do manual).
- `test_envelope.py`: validar que campos opcionais `None` são omitidos e campos obrigatórios sempre
  aparecem mesmo com valor `0`/`""`; validar ausência de `pretty_print` (nenhuma quebra de linha
  supérflua) e ausência de comentários.
- `test_lote.py`: validar erro em lote com mais de 50 eventos; validar erro em lote misto com evento de
  fechamento; validar única declaração `<?xml version...?>` no XML final mesmo com múltiplos eventos
  embutidos.
- `test_http_client.py`: usar `requests_mock` para simular cada código HTTP da tabela da seção 4.4/5.2 e
  garantir o mapeamento correto para a exceção esperada; simular 429 seguido de 201 para testar o retry.
- `test_consulta_recibo.py`: para cada um dos 20 endpoints, testar a montagem correta da URL (path
  params na ordem certa) com `requests_mock`, incluindo os dois pares "com parâmetro"/"sem parâmetro"
  (R-4010 com/sem CPF, R-4020 com/sem CNPJ).
- `test_boas_praticas.py`: testar ordenação por precedência e rejeição de lote misto com fechamento.

Cobertura mínima recomendada: 90% nos módulos `identificador.py`, `validadores/`, `envelope.py`,
`lote.py`, `parsers.py` (lógica pura, fácil de testar sem rede real).

---

## 17. Empacotamento

`setup.py` (mesmo padrão do repositório atual, atualizado):

```python
from setuptools import setup, find_packages

with open("README.md", "r") as arq:
    readme = arq.read()

setup(
    name="py_reinf",
    version="0.1.0",
    license="MIT License",
    author="Yuri Gomes",
    long_description=readme,
    long_description_content_type="text/markdown",
    author_email="yurialdegomes@gmail.com",
    keywords="efd-reinf reinf sped receita-federal",
    description=u"Wrapper não oficial para comunicação com a EFD-Reinf (Receita Federal)",
    packages=find_packages(include=["py_reinf", "py_reinf.*"]),
    install_requires=[
        "requests>=2.31",
        "lxml>=5.2",
        "signxml>=4.0",
        "cryptography>=42.0",
        "requests-pkcs12>=1.25",
    ],
    python_requires=">=3.10",
)
```

Adicionar `pyproject.toml` mínimo apontando `build-backend = "setuptools.build_meta"` (compatibilidade
com ferramentas modernas de instalação), mantendo `setup.py` como fonte de metadados (consistente com o
padrão do repositório original).

Atualizar `.gitignore` (adicionar `*.pfx`, `*.p12`, `.env` — nunca versionar certificados/segredos),
`README.md` (novo, em português, descrevendo o propósito, exemplos de uso completos de ponta a ponta —
gerar evento, montar lote, assinar, enviar, consultar — e a seção "Limitações e próximos passos"
explicando a Fase 6), e `LICENSE` (manter MIT).

---

## 18. `docs/FONTES_XSD.md` — Como completar a Fase 6

Conteúdo esperado deste documento (a ser escrito pela IA executora):

1. Onde obter os "Pacotes de liberação" oficiais com os XSDs de cada evento (portal SPED / Receita
   Federal — buscar por "EFD-Reinf leiautes XSD" na área de downloads oficial; e/ou repositório GitHub
   oficial do eSocial/Reinf, se disponível).
2. Checklist por evento a preencher: nome exato do namespace/versão vigente, nome exato da tag raiz
   (`evtXxxxx`), nome exato da tag de conteúdo (`infoXxxxx`), lista de campos com tipo/tamanho/
   obrigatoriedade/cardinalidade, grupos repetíveis (ex.: `nfs` no R-2010) modelados como
   `list[dataclass]` aninhado.
3. Processo de validação: usar `lxml.etree.XMLSchema(etree.parse(caminho_xsd))` para validar o XML
   gerado pela dataclass **antes** de considerar o evento "pronto para produção" — isso opera como teste
   de aceitação automatizado por evento (`tests/test_eventos_xsd.py`, parametrizado, pulando eventos cujo
   XSD ainda não foi adicionado ao repositório de testes).
4. Reforçar que o **envelope do lote** (`lote.py`) também precisa ser validado contra
   `envioLoteEventosAssincrono-v1_00_00.xsd` e `retornoLoteEventosAssincrono-v1_00_00.xsd` e o parser de
   recibo contra `retornoRecibosChaveEvento-v1_05_01.xsd`, já que a estrutura interna exata do lote foi
   assumida por convenção neste plano (seção 13) e não confirmada por schema.

---

## 19. Ordem de execução recomendada (fases)

1. **Fase 1 — Fundação**: `config.py`, `exceptions.py`, `certificado.py`, `identificador.py`,
   `validadores/` + testes unitários. (100% especificado pelo manual, sem ambiguidade.)
2. **Fase 2 — XML e assinatura**: `xml_utils.py`, `envelope.py`, `assinatura.py` + testes com certificado
   autoassinado de teste.
3. **Fase 3 — Transporte**: `http_client.py` (mTLS + retry + mapeamento de erros) + testes com
   `requests_mock`.
4. **Fase 4 — Lote e consulta**: `lote.py`, `parsers.py`, `boas_praticas.py`, métodos de
   `enviar_lote`/`consultar_lote`/`aguardar_processamento` no `ReinfClient`.
5. **Fase 5 — Consulta de recibo**: `consulta_recibo/endpoints.py`, `consulta_recibo/respostas.py`, os
   20 métodos `consultar_recibo_*` no `ReinfClient` + testes (esta fase também é 100% especificada pelo
   manual).
6. **Fase 6 — Conteúdo de negócio dos eventos**: obter XSDs oficiais (ver `docs/FONTES_XSD.md`),
   completar os `TODO(Fase 6)` em cada `eventos/rXXXX.py`, adicionar testes de validação contra XSD.
7. **Fase 7 — Polimento**: README completo com exemplos ponta a ponta, `CHANGELOG.md`, exemplos em
   `examples/`, revisão de cobertura de testes, remoção definitiva de qualquer resquício do `py_bling`.

---

## 20. Resumo das decisões já confirmadas com o usuário

| Decisão | Escolha |
|---|---|
| Conteúdo de negócio dos eventos | Builders tipados completos (dataclasses) para todos os eventos citados no manual — com scaffold + XSD pendente onde a fonte não detalha os campos (Fase 6) |
| Certificado digital | Apenas A1 (arquivo PFX/P12), com interface `CertificadoBase` já desenhada para permitir A3 no futuro |
| Assinatura XML | `signxml`, configurado para enveloped + RSA-SHA256 + C14N clássico (`REC-xml-c14n-20010315`) + `EndCertOnly` |
| Nome do pacote | `py_reinf` |
