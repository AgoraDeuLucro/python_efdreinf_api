from lxml import etree


def add_texto(pai: etree._Element, tag: str, valor, obrigatorio: bool = False):
    """Adiciona tag filha respeitando otimizacao da secao 7.4 do manual."""
    if valor is None and not obrigatorio:
        return None
    elemento = etree.SubElement(pai, tag)
    elemento.text = str(valor) if valor is not None else ""
    return elemento


def serializar_xml(elemento: etree._Element, com_declaracao: bool = False) -> bytes:
    """Serializa XML sem pretty_print nem comentarios."""
    corpo = etree.tostring(elemento, xml_declaration=False, encoding="UTF-8")
    if com_declaracao:
        return b'<?xml version="1.0" encoding="UTF-8"?>' + corpo
    return corpo


def escape_conteudo_xml(texto: str) -> str:
    """Escapa caracteres especiais em conteudo XML (secao 3.1)."""
    return (
        texto.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
