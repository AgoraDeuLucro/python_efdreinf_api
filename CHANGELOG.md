# Changelog

## 0.3.0

- **Quebra de compatibilidade:** o suporte ao eSocial foi removido desta lib.
  Os pacotes `py_reinf.esocial`, os testes `tests/esocial`, os schemas
  `schemas/esocial` e `docs/FONTES_XSD_ESOCIAL.md` saíram. O eSocial agora vive
  na lib independente `py_esocial` (repositório AgoraDeuLucro/python_esocialws_api, versão 0.3.0).
- `identificador`: removido o modo eSocial (`_ID_PATTERN_ESOCIAL`, `_gerar_esocial`
  e o parâmetro `modo`); a geração de Id passa a ser só da EFD-Reinf.
- `__version__` sincronizado com o `setup.py` (estava em 0.2.1).
- CI: novo workflow `.github/workflows/testes.yml` rodando o pytest em Python 3.10 a 3.13.

## 0.2.1

- `formatar_valor_reinf` em `xml_utils` normaliza monetarios para o padrao XSD
  ``N,DD`` (virgula), aceitando str/int/float/Decimal
- R-4020: serializacao de `infoPgto`/`retencoes` (e demais valores do bloco)
  passa pelos campos monetarios via o helper; docstrings de `InfoPgto`/`Retencoes`
  documentam o mapeamento correto (`vlrBruto` + `retencoes`, sem `infoIR`/`infoAgRet`)

## 0.2.0

- Todos os 18 eventos de negocio (R-1000 a R-4099) implementados como dataclasses
  tipadas fieis aos XSDs oficiais v2.1.2 "CNPJ Alfanumerico" (ver docs/FONTES_XSD.md)
- Novo evento R-9000 (Exclusao) implementado
- `IdeEvento` estendido com campos opcionais (`ind_retif`, `nr_recibo`, `per_apur`,
  `dt_apuracao`) para suportar as variacoes de `ideEvento` entre categorias de evento
- Novo hook `EventoBase.montar_conteudo_ide_contri` para eventos cujo XSD aninha
  conteudo adicional dentro de `ideContri` em vez de um elemento `info{Nome}` separado
- `GeradorIdEvento` atualizado para o novo padrao de `id` de 36 posicoes com bloco
  alfanumerico de 12 posicoes (CNPJ alfanumerico)
- Atributo `id` do elemento raiz do evento corrigido para minusculo (`id`), conforme
  XSDs oficiais
- `EventoBase` agora usa `@dataclass(kw_only=True)` para maior flexibilidade na
  definicao de campos obrigatorios por evento

## 0.1.0

- Implementacao inicial do pacote `py_reinf`
- Camada de protocolo: envio/consulta de lote assincrono, 20 endpoints de consulta de recibo
- Certificado A1, assinatura XML-DSig, gerador de ID, validadores de processo
- Scaffold de 18 tipos de evento (campos de negocio pendentes - ver docs/FONTES_XSD.md)
