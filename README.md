# py_reinf

Wrapper Python não oficial para comunicação com a **EFD-Reinf** (Receita Federal).

**Versão atual: 0.3.0**

> **Aviso de migração (0.3.0):** o eSocial saiu desta lib. A partir da versão 0.3.0,
> o `py_reinf` cuida só da EFD-Reinf. Para os eventos do eSocial, use a lib
> independente **`py_esocial`** (repositório
> [AgoraDeuLucro/python_esocialws_api](https://github.com/AgoraDeuLucro/python_esocialws_api)).
> Quem importava `py_reinf.esocial` deve trocar para `py_esocial`.

# Material de apoio

O primeiro passo é ter o código de sua biblioteca separado em uma pasta



*   meu\_pacote/ # Pasta do projeto
    *   codigos\_da\_biblioteca/ # Diretório onde deve ficar os códigos de sua biblioteca
    *   LICENCE # Um arquivo com a licença da sua lib
    *   [README.MD](http://README.MD) # Uma descrição do projeto
    *   [setup.py](http://setup.py) # Código Python responsável pelo empacotamento



Adicione uma licença

```plain
The MIT License (MIT)

Copyright (c) [year] [fullname]

Permission is hereby granted, free of charge, to any person obtaining a copy of
this software and associated documentation files (the "Software"), to deal in
the Software without restriction, including without limitation the rights to
use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of
the Software, and to permit persons to whom the Software is furnished to do so,
subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS
FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR
COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER
IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN
CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
```



Adicione um readme

```markdown
# Sua descrição aqui
```



Instale a lib setuptools

```plain
pip install setuptools
```



Crie o [setup.py](http://setup.py)

```plain
from setuptools import setup

with open("README.md", "r") as arq:
    readme = arq.read()

setup(name='wrapper-panda-video',
    version='0.0.1',
    license='MIT License',
    author='Caio Sampaio',
    long_description=readme,
    long_description_content_type="text/markdown",
    author_email='caio@pythonando.com.br',
    keywords='panda video',
    description=u'Wrapper não oficial do Panda Video',
    packages=['panda_video'],
    install_requires=['requests'],)
```



Execute o comando

```plain
python3 setup.py sdist
```



Instale o twine para fazer o upload para o pypi

```plain
pip install twine
```



Crie uma conta no pypi



Execute o comando para criar um repositório de teste

```plain
twine upload --repository-url https://test.pypi.org/legacy/ dist/*
```



Ou para criar um repositório oficial:

```plain
twine upload dist/*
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
