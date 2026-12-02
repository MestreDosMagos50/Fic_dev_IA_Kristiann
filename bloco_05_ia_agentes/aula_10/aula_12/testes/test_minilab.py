import json
from datetime import date
from pathlib import Path
import sys
import tempfile
import unittest

AULA = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AULA / "mini_lab/ferramentas"))
from prazo import vencimento, feriados, situacao, referencia
from medir_sessao import resumir, medir, delegacoes


def mensagem(agente="assessor", modelo="gpt-5.6-luna", partes=None):
    return {"info": {"role": "assistant", "agent": agente, "modelID": modelo,
                     "tokens": {"input": 100, "cache": {"read": 50, "write": 0},
                                "output": 20, "reasoning": 10}}, "parts": partes or []}


class Prazos(unittest.TestCase):
    def test_quatro_vencimentos_incluindo_feriados(self):
        fer = feriados()
        casos = [(date(2026, 9, 28), 15, "corridos", date(2026, 10, 13)),
                 (date(2026, 10, 1), 30, "corridos", date(2026, 11, 3)),
                 (date(2026, 10, 2), 10, "uteis", date(2026, 10, 19)),
                 (date(2026, 10, 6), 20, "corridos", date(2026, 10, 26))]
        for inicio, dias, tipo, esperado in casos:
            with self.subTest(inicio=inicio):
                self.assertEqual(vencimento(inicio, dias, tipo, fer), esperado)
                self.assertEqual(situacao((esperado - referencia()).days),
                                 "URGENTE" if esperado == date(2026, 10, 13) else "NO PRAZO")
                self.assertEqual(situacao((esperado - date(2026, 11, 26)).days), "VENCIDO")
        self.assertEqual(referencia(), date(2026, 10, 8))

    def test_limites_de_urgencia(self):
        self.assertEqual([situacao(i) for i in [-1, 0, 5, 6, 10, 11]],
                         ["VENCIDO", "URGENTE", "URGENTE", "ATENÇÃO", "ATENÇÃO", "NO PRAZO"])

    def test_argumentos_invalidos(self):
        for dias, tipo in [(0, "uteis"), (-1, "uteis"), (True, "uteis"), (3661, "corridos"), (10, "outro")]:
            with self.subTest(dias=dias, tipo=tipo), self.assertRaises(ValueError):
                vencimento(date(2026, 10, 1), dias, tipo, set())


class Medicao(unittest.TestCase):
    def test_agente_cache_raciocinio_e_contexto(self):
        dados = {"info": {"id": "teste"}, "messages": [mensagem()]}
        r = resumir(dados)
        self.assertEqual(r["agente"], "assessor")
        self.assertEqual(r["saida"], 30)
        self.assertEqual(r["contexto_final_estimado"], 180)
        self.assertAlmostEqual(r["custo_usd"], (100*.2 + 50*.02 + 30*1.2)/1e6)

    def test_sem_uso_e_modelo_desconhecido_nao_viram_gratis(self):
        self.assertIsNone(resumir({"info": {}, "messages": []})["custo_usd"])
        self.assertIsNone(resumir({"info": {}, "messages": [mensagem(modelo="inexistente")]})["custo_usd"])

    def test_delegacoes_e_sessao_reutilizada_nao_duplica_consumo(self):
        parte = {"type": "tool", "tool": "task", "state": {"status": "completed",
                 "input": {"subagent_type": "revisor-lgpd", "prompt": "Revisar a minuta"},
                 "output": "APROVADA", "metadata": {"sessionId": "filha"}}}
        raiz = {"info": {"id": "raiz"}, "messages": [mensagem(partes=[parte, parte])]}
        filha = {"info": {"id": "filha"}, "messages": [mensagem(agente="revisor-lgpd")]}
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"raiz.json"
            path.write_text(json.dumps(raiz))
            (Path(d)/"filha.json").write_text(json.dumps(filha))
            r = medir(str(path))
        self.assertEqual(len(r["sessoes"]), 2)
        self.assertAlmostEqual(r["total_usd"], 2 * resumir(raiz)["custo_usd"])
        self.assertEqual(delegacoes(raiz)[0]["enviado"], "Revisar a minuta")
        self.assertEqual(delegacoes(raiz)[0]["devolvido"], "APROVADA")

    def test_exportacao_filha_ausente_invalida_total(self):
        parte = {"type": "tool", "tool": "task", "state": {"metadata": {"sessionId": "ausente"}}}
        dados = {"info": {"id": "raiz"}, "messages": [mensagem(partes=[parte])]}
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"raiz.json"
            path.write_text(json.dumps(dados))
            r=medir(str(path))
        self.assertFalse(r["medicao_completa"])
        self.assertIsNone(r["total_usd"])
        self.assertTrue(r["erros"])


if __name__ == "__main__":
    unittest.main()
