# py_reinf

Wrapper Python não oficial para comunicação com a **EFD-Reinf** (Receita Federal).

## Instalação

```bash
pip install -e .
pip install -r requirements-dev.txt
```

## Uso básico

```python
from py_reinf import (
    Ambiente,
    CertificadoA1,
    IdeContribuinte,
    IdeEvento,
    ReinfClient,
)
from py_reinf.eventos.r1000 import Contato, EventoR1000, Inclusao, IdePeriodo, InfoCadastro

cert = CertificadoA1.from_file("certificado.pfx", "senha")
client = ReinfClient(certificado=cert, ambiente=Ambiente.PRODUCAO_RESTRITA)

evento = EventoR1000(
    ide_evento=IdeEvento(tp_amb=Ambiente.PRODUCAO_RESTRITA, proc_emi=1, ver_proc="1.0"),
    ide_contri=IdeContribuinte(tp_insc=1, nr_insc="12345678"),
    operacao=Inclusao(
        ide_periodo=IdePeriodo(ini_valid="2024-01"),
        info_cadastro=InfoCadastro(
            class_trib="01",
            ind_escrituracao=0,
            ind_desoneracao=0,
            ind_acordo_isen_multa=0,
            contato=Contato(nm_ctt="Fulano de Tal", cpf_ctt="12345678901"),
        ),
    ),
)

xml_lote = client.montar_lote([evento])
protocolo = client.enviar_lote(xml_lote)
retorno = client.aguardar_processamento(protocolo.numero_protocolo)
```

## Eventos suportados

Todos os 18 eventos de negócio da EFD-Reinf (R-1000 a R-4099) e o evento R-9000
(exclusão) estão implementados como dataclasses tipadas em `py_reinf/eventos/`,
seguindo fielmente os XSDs oficiais v2.1.2 ("CNPJ Alfanumérico"). Consulte o docstring
de cada módulo `py_reinf/eventos/rXXXX.py` para a estrutura de campos e eventuais
observações de modelagem.

## Limitações

A camada de protocolo (envio/consulta de lote, consulta de recibos, assinatura, certificado) está implementada conforme o Manual de Orientação do Desenvolvedor v2.7.

O gerador de `Id` de evento (`py_reinf/identificador.py`) segue o padrão confirmado nos
XSDs oficiais para CNPJ alfanumérico, mas a quebra exata de campos dentro do atributo
`id` é uma inferência a partir do regex do XSD (não há fonte textual oficial
disponível neste projeto que descreva essa quebra) — reveja `GeradorIdEvento` antes de
uso em produção real com CNPJ alfanumérico.

## Licença

MIT
