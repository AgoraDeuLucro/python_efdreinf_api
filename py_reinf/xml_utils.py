import re
from decimal import Decimal, ROUND_HALF_UP, InvalidOperation

from lxml import etree

_VALOR_REINF_JA_FORMATADO = re.compile(r"^[0-9]{1,12},[0-9]{2}$")


def formatar_valor_reinf(valor) -> str | None:
    """Normaliza valor monetario para o padrao XSD EFD-Reinf: ``N,DD`` (virgula).

    Aceita ``None``, ``str`` ja formatada (``"1500,00"``), ``str`` com ponto
    (``"1500.00"``), ``int``, ``float`` ou ``Decimal``. Retorna ``None`` quando
    ``valor`` e ``None`` ou string vazia, para que ``add_texto`` omita a tag.
    """
    if valor is None:
        return None
    if isinstance(valor, str):
        texto = valor.strip()
        if not texto:
            return None
        if _VALOR_REINF_JA_FORMATADO.match(texto):
            return texto
        if "," in texto and "." in texto:
            # milhar BR: 1.234,56
            texto = texto.replace(".", "").replace(",", ".")
        elif "," in texto:
            texto = texto.replace(",", ".")
        try:
            decimal = Decimal(texto)
        except InvalidOperation as exc:
            raise ValueError(f"valor monetario invalido para EFD-Reinf: {valor!r}") from exc
    elif isinstance(valor, Decimal):
        decimal = valor
    elif isinstance(valor, bool):
        raise ValueError(f"valor monetario invalido para EFD-Reinf: {valor!r}")
    elif isinstance(valor, (int, float)):
        decimal = Decimal(str(valor))
    else:
        raise ValueError(f"valor monetario invalido para EFD-Reinf: {valor!r}")

    quantizado = decimal.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    inteiro, frac = f"{quantizado:.2f}".split(".")
    return f"{inteiro},{frac}"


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
