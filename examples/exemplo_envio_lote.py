"""Exemplo de envio de lote EFD-Reinf (requer certificado A1 real)."""

from py_reinf import Ambiente, CertificadoA1, IdeContribuinte, IdeEvento, ReinfClient
from py_reinf.eventos.r1000 import Contato, EventoR1000, Inclusao, IdePeriodo, InfoCadastro


def main():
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
    print("Protocolo:", protocolo.numero_protocolo)


if __name__ == "__main__":
    main()
