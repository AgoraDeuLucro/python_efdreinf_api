# Fontes dos XSDs oficiais da EFD-Reinf

## Pacote utilizado

Os leiautes de negócio foram implementados a partir do pacote oficial **"XSD EFD-Reinf
v2.1.2 - CNPJ Alfanumérico"** (schemas com suporte ao novo formato de CNPJ alfanumérico
da Receita Federal). O pacote continha 26 arquivos `.xsd`, cobrindo:

- Os 18 eventos de negócio documentados no Manual do Desenvolvedor v2.7 (R-1000 até
  R-4099).
- Um evento adicional não descrito no manual consultado na fase de planejamento, mas
  presente no pacote de schemas: **R-9000 (Evento de Exclusão)**, agora também
  implementado.
- Schemas de "retorno"/totalizadores da série R-9xxx (retorno-R-9001-evtTotal,
  retorno-R-9005-evtRet, retorno-R-9011-evtTotalContrib, retorno-R-9015-evtRetCons) —
  usados pelo backend para consolidar totais; não representam eventos submetidos pelo
  contribuinte e não geram dataclasses de evento nesta biblioteca.
- Os schemas de comunicação já cobertos nas Fases 1-5 (`envioLoteEventosAssincrono`,
  `retornoLoteEventosAssincrono`, `retornoRecibosChaveEvento`).

## Status por evento

Todos os 18 eventos de negócio do manual + R-9000 têm dataclasses completas e fiéis
aos XSDs oficiais em `py_reinf/eventos/rXXXX.py`. Cada módulo traz um docstring citando
o arquivo XSD fonte e observações de modelagem relevantes (ex.: divergência entre o
nome do namespace e a tag XML real, estruturas aninhadas fora do padrão comum, etc.).

## Descobertas importantes (v2.1.2 vs. versões anteriores)

- O atributo `id` do elemento raiz de cada evento é **minúsculo** (`id`, não `Id`) —
  diferente do atributo `Id` (maiúsculo) usado no wrapper `<evento>` do lote
  assíncrono (`envioLoteEventosAssincrono`/`retornoLoteEventosAssincrono`).
- O nome do evento usado no *namespace* (`nome_evento`) frequentemente difere da tag
  XML real do elemento filho de `<Reinf>` (`tag_evento`) — ex.: R-1000 usa
  `evtInfoContribuinte` no namespace mas a tag real é `evtInfoContri`.
- O padrão do atributo `id` mudou para `I{1}D{1}[0-9]{1}[0-9A-Z]{12}[0-9]{21}` (36
  posições, com bloco alfanumérico de 12 posições) — ver observações detalhadas em
  `py_reinf/identificador.py`.
- Eventos "tabela"/cadastrais (R-1000, R-1050, R-1070) seguem o padrão de escolha
  `inclusao`/`alteracao`/`exclusao`. Eventos periódicos (R-2010 a R-4080) não seguem
  esse padrão e têm campos adicionais obrigatórios em `ideEvento` (`indRetif`,
  `nrRecibo`, `perApur`) suportados nativamente por `py_reinf.envelope.IdeEvento`.
- Alguns eventos (R-2030, R-2040, R-3010) não possuem elemento de conteúdo
  `info{Nome}` separado — o conteúdo específico fica aninhado dentro de `ideContri`.
  Esses casos usam `tag_info = None` e o hook `EventoBase.montar_conteudo_ide_contri`.

## Validação contra XSD (trabalho futuro)

Os arquivos `.xsd` originais não foram versionados neste repositório (apenas
utilizados como fonte durante a implementação). Para validação estrita via
`lxml.etree.XMLSchema` em testes automatizados, copie o pacote de XSDs oficiais para
uma pasta local (ex.: `schemas/v2_01_02/`) e escreva testes que carreguem o XSD
correspondente a cada evento e validem o XML gerado por `evento.serializar()`.

Schemas de comunicação a validar:

- `envioLoteEventosAssincrono-v1_00_00.xsd`
- `retornoLoteEventosAssincrono-v1_00_00.xsd`
- `retornoRecibosChaveEvento-v1_05_01.xsd`
