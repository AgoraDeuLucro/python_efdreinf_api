from py_reinf.lote import CdRespostaLote
from py_reinf.parsers import parse_protocolo_lote, parse_retorno_lote


def test_parse_protocolo_lote_sucesso():
    xml = b"""<retornoLoteEventos>
        <status><cdResposta>1</cdResposta><descResposta>Lote recebido</descResposta></status>
        <dadosRecepcaoLote><protocoloEnvio>1.2.202401.0000000001</protocoloEnvio></dadosRecepcaoLote>
    </retornoLoteEventos>"""
    protocolo = parse_protocolo_lote(xml)
    assert protocolo.numero_protocolo == "1.2.202401.0000000001"
    assert protocolo.cd_resposta == CdRespostaLote.EM_PROCESSAMENTO
    assert protocolo.xml_bruto == xml


def test_parse_protocolo_lote_nr_protocolo_alternativo():
    xml = b"<retorno><nrProtocolo>ABC123</nrProtocolo><cdResposta>2</cdResposta></retorno>"
    protocolo = parse_protocolo_lote(xml)
    assert protocolo.numero_protocolo == "ABC123"
    assert protocolo.cd_resposta == CdRespostaLote.PROCESSADO_SUCESSO


def test_parse_protocolo_cd_resposta_invalido_vira_erro_interno():
    xml = b"<retorno><nrProtocolo>X</nrProtocolo><cdResposta>abc</cdResposta></retorno>"
    protocolo = parse_protocolo_lote(xml)
    assert protocolo.cd_resposta == CdRespostaLote.ERRO_INTERNO


def test_parse_protocolo_sem_cd_resposta():
    xml = b"<retorno><nrProtocolo>X</nrProtocolo></retorno>"
    protocolo = parse_protocolo_lote(xml)
    assert protocolo.cd_resposta == CdRespostaLote.ERRO_INTERNO


def test_parse_retorno_lote_com_eventos_e_recibos():
    xml = b"""<retornoLoteEventos>
        <numeroProtocolo>1.2.202401.0000000001</numeroProtocolo>
        <status><cdResposta>2</cdResposta></status>
        <evento Id="ID1123456780001992024010112000000001">
            <nrRecibo>9.9.9.0001</nrRecibo>
        </evento>
    </retornoLoteEventos>"""
    retorno = parse_retorno_lote(xml)
    assert retorno.numero_protocolo == "1.2.202401.0000000001"
    assert retorno.cd_resposta == CdRespostaLote.PROCESSADO_SUCESSO
    assert len(retorno.eventos) == 1
    assert retorno.eventos[0].id_evento == "ID1123456780001992024010112000000001"
    assert retorno.eventos[0].nr_recibo == "9.9.9.0001"
    assert retorno.eventos[0].ocorrencias == []


def test_parse_retorno_lote_com_ocorrencias():
    xml = b"""<retornoLoteEventos>
        <numeroProtocolo>P1</numeroProtocolo>
        <status><cdResposta>3</cdResposta></status>
        <evento Id="ID1123456780001992024010112000000001">
            <ocorrencia>
                <codigo>1010</codigo>
                <descricao>Erro de validacao</descricao>
                <tipo>1</tipo>
                <localizacao>/evtInfoContri</localizacao>
            </ocorrencia>
        </evento>
    </retornoLoteEventos>"""
    retorno = parse_retorno_lote(xml)
    assert retorno.cd_resposta == CdRespostaLote.PROCESSADO_COM_OCORRENCIAS
    assert len(retorno.eventos) == 1
    ocorrencias = retorno.eventos[0].ocorrencias
    assert len(ocorrencias) == 1
    assert ocorrencias[0].codigo == "1010"
    assert ocorrencias[0].descricao == "Erro de validacao"
    assert ocorrencias[0].tipo == "1"
    assert ocorrencias[0].localizacao == "/evtInfoContri"


def test_parse_retorno_lote_sem_eventos():
    xml = b"<retorno><nrProtocolo>P2</nrProtocolo><cdResposta>9</cdResposta></retorno>"
    retorno = parse_retorno_lote(xml)
    assert retorno.numero_protocolo == "P2"
    assert retorno.cd_resposta == CdRespostaLote.LOTE_NAO_ENCONTRADO
    assert retorno.eventos == []
