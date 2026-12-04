import re
import threading
from collections import defaultdict
from datetime import datetime
from typing import Literal

# Padrao do atributo "id" confirmado nos XSDs oficiais v2.1.2 ("CNPJ Alfanumerico"):
# I{1}D{1}[0-9]{1}[0-9A-Z]{12}[0-9]{21}, 36 posicoes totais.
_ID_PATTERN = re.compile(r"^ID[12][0-9A-Z]{12}[0-9]{21}$")

# Padrao numerico do eSocial (Manual do Desenvolvedor v1.16, secao 8.3): 36 posicoes.
_ID_PATTERN_ESOCIAL = re.compile(r"^ID[12][0-9A-Z]{14}[0-9]{19}$")


class GeradorIdEvento:
    """Gerador thread-safe de Id de evento.

    Regra original (Manual do Desenvolvedor, secao 2.5, formato totalmente numerico e ja
    superado por versoes mais novas de XSD):
        ID + T(1) + nrInsc padded a direita com zeros ate 14 posicoes (numerico) +
        AAAAMMDD(8) + HHMMSS(6) + QQQQQ(5) = 36 posicoes.

    A partir do pacote de XSDs v2.1.2 ("CNPJ Alfanumerico"), o atributo `id` dos eventos
    segue o padrao `I{1}D{1}[0-9]{1}[0-9A-Z]{12}[0-9]{21}` (36 posicoes) -- ou seja, o bloco
    do numero de inscricao passou a ter 12 posicoes alfanumericas (ao inves de 14 numericas)
    e o bloco numerico final passou a ter 21 digitos (ao inves de 19).

    ATENCAO: nenhuma fonte textual disponivel neste projeto (o Manual do Desenvolvedor v2.7
    descreve apenas o formato legado 100% numerico) explica literalmente essa nova quebra de
    campos -- ela e inferida a partir do padrao regex do proprio XSD. A inferencia adotada
    aqui e:

        ID + T(1) + [raiz+ordem alfanumerico, 12 posicoes] + [DV(2) + AAAAMMDD(8) + HHMMSS(6)
        + QQQQQ(5) = 21 digitos]

    Os 2 digitos verificadores do CNPJ permanecem sempre numericos (mesmo no CNPJ
    alfanumerico), o que motiva coloca-los no bloco numerico final. Para CPF (11 digitos
    numericos, sem nocao de raiz/DV separada neste esquema de 12+2), os digitos sao colocados
    nas 12 posicoes alfanumericas (padding a direita com zero) e o par de digitos que seria o
    DV do CNPJ e preenchido com "00".

    CONFIRME esta quebra de campos com a documentacao oficial da Receita Federal/Serpro antes
    de usar em producao real com CNPJ alfanumerico -- trata-se de inferencia a partir do
    schema, nao de uma regra textual explicita.

    O parametro ``modo`` permite gerar Ids no formato do eSocial (Manual v1.16 §8.3) sem
    alterar o comportamento default da EFD-Reinf. Em ``modo="esocial"``, o ``nrInsc`` e
    preenchido com zeros a direita ate 14 posicoes (raiz CNPJ + zeros evita o erro 609).
    """

    def __init__(self):
        self._lock = threading.Lock()
        self._ultimo_por_chave: dict[tuple[str, str, str], int] = defaultdict(int)

    def gerar(
        self,
        tp_insc: int,
        nr_insc: str,
        momento: datetime | None = None,
        modo: Literal["reinf", "esocial"] = "reinf",
    ) -> str:
        """Gera o Id unico do evento (36 posicoes).

        Args:
            tp_insc: Tipo de inscricao (1=CNPJ, 2=CPF).
            nr_insc: Numero de inscricao (CNPJ completo, CNPJ base ou CPF).
            momento: Data/hora de geracao; usa ``datetime.now()`` se omitido.
            modo: ``"reinf"`` (padrao, XSD v2.1.2 alfanumerico) ou ``"esocial"``
                (Manual eSocial §8.3 — nrInsc com zeros a direita ate 14).

        Returns:
            Id no formato de 36 caracteres exigido pelo XSD/manual correspondente.

        Raises:
            ValueError: Se ``tp_insc``, ``nr_insc`` ou o sequencial forem invalidos.

        Documentação:
            EFD-Reinf XSD v2.1.2 (modo reinf); Manual eSocial v1.16 §8.3 (modo esocial).
        """
        if tp_insc not in (1, 2):
            raise ValueError("tp_insc deve ser 1 (CNPJ) ou 2 (CPF).")

        nr_insc_limpo = nr_insc.strip().upper()
        if not nr_insc_limpo or len(nr_insc_limpo) > 14:
            raise ValueError("nr_insc deve ter ate 14 caracteres.")
        if not re.fullmatch(r"[0-9A-Z]+", nr_insc_limpo):
            raise ValueError("nr_insc deve conter apenas digitos e letras maiusculas A-Z.")

        momento = momento or datetime.now()
        aaammdd = momento.strftime("%Y%m%d")
        hhmmss = momento.strftime("%H%M%S")

        if modo == "esocial":
            return self._gerar_esocial(tp_insc, nr_insc_limpo, aaammdd, hhmmss)

        if tp_insc == 1 and nr_insc_limpo.isdigit() and len(nr_insc_limpo) == 14:
            # CNPJ numerico "classico": raiz+ordem (12) + DV (2)
            bloco_alfanumerico = nr_insc_limpo[:12]
            dv = nr_insc_limpo[12:14]
        elif tp_insc == 1:
            # CNPJ alfanumerico: primeiros 12 caracteres = raiz+ordem; ultimos 2 = DV numerico
            padded = nr_insc_limpo.ljust(14, "0")
            possivel_dv = padded[12:14]
            dv = possivel_dv if possivel_dv.isdigit() else "00"
            bloco_alfanumerico = padded[:12]
        else:
            # CPF: 11 digitos numericos, sem DV separado neste esquema
            bloco_alfanumerico = nr_insc_limpo.ljust(12, "0")
            dv = "00"

        chave = (str(tp_insc), bloco_alfanumerico, aaammdd + hhmmss)
        with self._lock:
            self._ultimo_por_chave[chave] += 1
            sequencial = self._ultimo_por_chave[chave]
            if sequencial > 99999:
                raise ValueError(
                    "Mais de 99999 eventos gerados no mesmo segundo para o contribuinte."
                )

        id_evento = f"ID{tp_insc}{bloco_alfanumerico}{dv}{aaammdd}{hhmmss}{sequencial:05d}"
        if not _ID_PATTERN.match(id_evento):
            raise ValueError(f"Id gerado nao corresponde ao padrao do XSD: {id_evento}")
        return id_evento

    def _gerar_esocial(
        self, tp_insc: int, nr_insc_limpo: str, aaammdd: str, hhmmss: str
    ) -> str:
        """Gera Id no formato eSocial (raiz/base + zeros a direita ate 14)."""
        bloco_insc = nr_insc_limpo.ljust(14, "0")
        chave = (f"esocial:{tp_insc}", bloco_insc, aaammdd + hhmmss)
        with self._lock:
            self._ultimo_por_chave[chave] += 1
            sequencial = self._ultimo_por_chave[chave]
            if sequencial > 99999:
                raise ValueError(
                    "Mais de 99999 eventos gerados no mesmo segundo para o contribuinte."
                )
        id_evento = f"ID{tp_insc}{bloco_insc}{aaammdd}{hhmmss}{sequencial:05d}"
        if not _ID_PATTERN_ESOCIAL.match(id_evento):
            raise ValueError(f"Id eSocial gerado nao corresponde ao padrao: {id_evento}")
        return id_evento


gerador_padrao = GeradorIdEvento()
