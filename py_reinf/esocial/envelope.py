"""Envelope XML dos eventos eSocial (raiz ``eSocial``)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from lxml import etree

from py_reinf.config import Ambiente
from py_reinf.xml_utils import add_texto

from .config import NAMESPACE_BASE, NAMESPACE_EVT_VERSAO

if TYPE_CHECKING:
    from .eventos.base import EventoBase


@dataclass
class IdeEvento:
    """Identificacao do evento (bloco ``ideEvento``).

    Campos extras sao omitidos quando ``None``. A ordem de emissao segue o XSD:
    indRetif, nrRecibo, perApur, tpAmb, procEmi, verProc (campos aplicaveis variam
    por leiaute).
    """

    tp_amb: Ambiente
    proc_emi: int
    ver_proc: str
    ind_retif: int | None = None
    nr_recibo: str | None = None
    per_apur: str | None = None


@dataclass
class IdeEmpregador:
    """Identificacao do empregador (``ideEmpregador``)."""

    tp_insc: int
    nr_insc: str


class EnvelopeEventoESocial:
    """Monta ``eSocial`` > ``evtXXXX`` > ideEvento / ideEmpregador / infoXXXX.

    Documentação:
        Manual eSocial v1.16 §8; leiautes S-1.3.
    """

    def montar(self, evento: EventoBase) -> etree._Element:
        """Monta o XML do evento ainda nao assinado.

        Args:
            evento: Instancia concreta de evento S.

        Returns:
            Elemento raiz ``eSocial`` com atributo ``Id`` maiusculo no evt.

        Documentação:
            Manual eSocial v1.16 §8.2–8.3 (atributo Id).
        """
        namespace = f"{NAMESPACE_BASE}/evt/{evento.nome_evento}/{NAMESPACE_EVT_VERSAO}"
        if evento.versao_leiaute:
            namespace = f"{NAMESPACE_BASE}/evt/{evento.nome_evento}/{evento.versao_leiaute}"
        raiz = etree.Element("eSocial", nsmap={None: namespace})
        evt = etree.SubElement(raiz, evento.tag_evento, attrib={"Id": evento.id_evento})

        ide_evt = evento.ide_evento
        ide_evento = etree.SubElement(evt, "ideEvento")
        add_texto(ide_evento, "indRetif", ide_evt.ind_retif)
        add_texto(ide_evento, "nrRecibo", ide_evt.nr_recibo)
        add_texto(ide_evento, "perApur", ide_evt.per_apur)
        add_texto(ide_evento, "tpAmb", int(ide_evt.tp_amb), obrigatorio=True)
        add_texto(ide_evento, "procEmi", ide_evt.proc_emi, obrigatorio=True)
        add_texto(ide_evento, "verProc", ide_evt.ver_proc, obrigatorio=True)

        ide_emp = etree.SubElement(evt, "ideEmpregador")
        add_texto(ide_emp, "tpInsc", evento.ide_empregador.tp_insc, obrigatorio=True)
        add_texto(ide_emp, "nrInsc", evento.ide_empregador.nr_insc, obrigatorio=True)

        if evento.tag_info:
            info = etree.SubElement(evt, evento.tag_info)
            evento.montar_conteudo_especifico(info)
        else:
            evento.montar_conteudo_especifico(evt)

        return raiz
