# Fontes oficiais — eSocial (família S)

## Pacotes baixados

| Pacote | Versão / identificação | URL de download | Data do download |
| --- | --- | --- | --- |
| Pacote de Comunicação eSocial v.1.6 | v1.6 (CNPJ numérico) | https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/pacote-de-comunicacao-esocial-v1-6.zip/@@download/file | 2026-12-04 |
| Esquemas XSD eSocial – Leiautes v. S-1.3 (até NT 08/2026) – produção em 01/12/2026 | `2026-12-01_esquemas_xsd_v_s_01_03_00.zip` | https://www.gov.br/esocial/pt-br/documentacao-tecnica/manuais/2026-12-01_esquemas_xsd_v_s_01_03_00.zip/@@download/file | 2026-12-04 |

Página índice: https://www.gov.br/esocial/pt-br/documentacao-tecnica

Manual de referência: Manual de Orientação do Desenvolvedor do eSocial v1.16.

## Conteúdo em `schemas/esocial/`

### Comunicação (`schemas/esocial/comunicacao/` + `schemas/esocial/wsdl/`)

Copiados do Pacote de Comunicação v1.6 (sem edição):

- `EnvioLoteEventos-v1_1_1.xsd`
- `RetornoEnvioLoteEventos-v1_1_0.xsd`
- `ConsultaLoteEventos-v1_0_0.xsd`
- `RetornoProcessamentoLote-v1_3_0.xsd`
- `RetornoEvento-v1_3_0.xsd`
- `ConsultaIdentificadoresEventosEmpregador-v1_0_0.xsd`
- `ConsultaIdentificadoresEventosTabela-v1_0_0.xsd`
- `ConsultaIdentificadoresEventosTrabalhador-v1_0_0.xsd`
- `RetornoConsultaIdentificadoresEventos-v1_0_0.xsd`
- `SolicitacaoDownloadEventosPorId-v1_0_0.xsd`
- `SolicitacaoDownloadEventosPorNrRecibo-v1_0_0.xsd`
- `RetornoSolicitacaoDownloadEventos-v1_0_0.xsd`
- `xmldsig-core-schema.xsd`
- WSDLs: `WsEnviarLoteEventos-v1_1_0.wsdl`, `WsConsultarLoteEventos-v1_1_0.wsdl`, `WsConsultarIdentificadoresEventos-v1_0_0.wsdl`, `WsSolicitarDownloadEventos-v1_0_0.wsdl`

### Leiautes S-1.3 (raiz de `schemas/esocial/`)

Copiados do zip `2026-12-01_esquemas_xsd_v_s_01_03_00.zip` (sem edição), entre outros:

- Eventos: `evtInfoEmpregador`, `evtTabEstab`, `evtTabRubrica`, `evtTabProcesso`, `evtAdmissao`, `evtAltContratual`, `evtDeslig`, `evtTSVInicio`, `evtTSVTermino`, `evtRemun`, `evtPgtos`, `evtFechaEvPer`, `evtExclusao`
- Totalizadores: `evtBasesTrab`, `evtIrrfBenef`, `evtBasesFGTS`, `evtCS`, `evtIrrf`, `evtFGTS`
- Compartilhados: `tipos.xsd`, `xmldsig-core-schema.xsd`

Namespace dos eventos: `http://www.esocial.gov.br/schema/evt/{nome}/v_S_01_03_00`.

**Não inventar nem editar XSD.** Qualquer arquivo nesta pasta deve ser cópia bit-a-bit do pacote oficial.
