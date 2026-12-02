"""Casos de negócio: calendário, estados e entradas inválidas."""
import unittest
from datetime import date

import servidor_protocolo as servidor


class RegrasProtocolo(unittest.TestCase):
    def test_corridos_com_feriado_no_termo(self):
        # 20 corridos de 08/10 terminam em 28/10, sem expediente na tabela.
        self.assertEqual(servidor._vencimento("acesso_informacao", date(2026, 10, 8))[0], date(2026, 10, 29))

    def test_uteis_excluem_entrada_feriado_e_fim_de_semana(self):
        self.assertEqual(servidor._vencimento("certidao", date(2026, 9, 4))[0], date(2026, 9, 21))

    def test_concluido_nao_vence(self):
        registro = dict(servidor._protocolos()[0], situacao="concluido")
        estado, restam, _ = servidor._situacao_prazo(registro, date(2027, 1, 1))
        self.assertEqual((estado, restam), ("concluído", None))

    def test_suspenso_nao_ganha_alerta_de_vencimento(self):
        registro = dict(servidor._protocolos()[0], situacao="aguardando_documentacao")
        estado, restam, _ = servidor._situacao_prazo(registro, date(2027, 1, 1))
        self.assertIn("suspenso", estado)
        self.assertIsNone(restam)

    def test_consulta_normaliza_numero(self):
        self.assertEqual(servidor._buscar(" prot-2026-0381 ")["numero"], "PROT-2026-0381")

    def test_consulta_rejeita_numero_invalido_ou_inexistente(self):
        for numero in ["", "abc", "PROT-2026-9999", None]:
            with self.subTest(numero=numero), self.assertRaises(servidor.ToolError):
                servidor.consultar_protocolo(numero)

    def test_listagem_rejeita_argumentos_invalidos(self):
        for dias in [-1, 366, True, 2.5]:
            with self.subTest(dias=dias), self.assertRaises(servidor.ToolError):
                servidor.listar_pendencias(dias=dias)
        with self.assertRaises(servidor.ToolError):
            servidor.listar_pendencias(setor=None)

    def test_listagem_filtra_sem_vazar_outros_setores(self):
        texto = servidor.listar_pendencias(setor="Gestão de Pessoas")
        self.assertIn("Gestão de Pessoas", texto)
        self.assertNotIn("Assessoria Jurídica", texto)


if __name__ == "__main__":
    unittest.main()
