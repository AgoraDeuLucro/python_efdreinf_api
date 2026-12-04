"""Validacao local de eventos contra XSDs oficiais em ``schemas/esocial/``."""

from __future__ import annotations

from pathlib import Path

from lxml import etree

from py_reinf.exceptions import ValidacaoLocalError

_SCHEMAS_DIR = Path(__file__).resolve().parents[2] / "schemas" / "esocial"


def localizar_xsd(nome_arquivo: str) -> Path | None:
    """Localiza um arquivo XSD em ``schemas/esocial/``.

    Args:
        nome_arquivo: Nome do arquivo (ex.: ``S-1000-....xsd``) ou padrao parcial.

    Returns:
        Caminho do XSD se existir; ``None`` caso contrario.

    Documentação:
        docs/FONTES_XSD_ESOCIAL.md — XSDs oficiais, nunca inventados.
    """
    if not _SCHEMAS_DIR.is_dir():
        return None
    direto = _SCHEMAS_DIR / nome_arquivo
    if direto.is_file():
        return direto
    matches = sorted(_SCHEMAS_DIR.glob(f"*{nome_arquivo}*"))
    return matches[0] if matches else None


def validar_xml_contra_xsd(xml_bytes: bytes, xsd_path: Path) -> None:
    """Valida ``xml_bytes`` contra o XSD informado.

    Args:
        xml_bytes: Documento XML a validar.
        xsd_path: Caminho do arquivo XSD oficial.

    Raises:
        ValidacaoLocalError: Se a validacao falhar ou o XSD for invalido.

    Documentação:
        Manual eSocial v1.16 §4 — validacao por Schema XML.
    """
    try:
        schema_doc = etree.parse(str(xsd_path))
        schema = etree.XMLSchema(schema_doc)
        doc = etree.fromstring(xml_bytes)
        if not schema.validate(doc):
            erros = "; ".join(str(e) for e in schema.error_log)
            raise ValidacaoLocalError(f"XML invalido para {xsd_path.name}: {erros}")
    except ValidacaoLocalError:
        raise
    except Exception as exc:
        raise ValidacaoLocalError(f"Falha ao validar XSD {xsd_path}: {exc}") from exc


def validar_evento_se_xsd_disponivel(codigo: str, xml_bytes: bytes) -> None:
    """Valida o evento se houver XSD correspondente em ``schemas/esocial/``.

    Args:
        codigo: Codigo do evento (ex.: ``S-1000``).
        xml_bytes: XML serializado do evento (antes da assinatura).

    Raises:
        ValidacaoLocalError: Se o XSD existir e a validacao falhar.

    Documentação:
        Plano de implementacao — validacao local antes de assinar.
    """
    xsd = localizar_xsd(codigo)
    if xsd is None:
        # Sem XSD oficial versionado: nao inventa schema; apenas nao valida.
        return
    validar_xml_contra_xsd(xml_bytes, xsd)
