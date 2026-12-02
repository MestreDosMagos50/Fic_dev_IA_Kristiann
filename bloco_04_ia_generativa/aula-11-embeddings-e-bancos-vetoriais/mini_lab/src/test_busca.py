"""Verifica métricas, gabarito e persistência sem API ou download de pesos."""

import copy
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from banco_vetorial import abrir_colecao, buscar, buscar_por_numero, indexar
from dados import assinatura, carregar_dados, validar_dados
from embeddings import prefixar_e5
from metricas import calcular_metricas, posicao_correta


class TestMetricas(unittest.TestCase):
    def test_ranking_com_ausencia_e_empate_de_acertos(self):
        m = calcular_metricas([1, 2, 4, None])
        self.assertEqual(m["acerto_top1"], 0.25)
        self.assertAlmostEqual(m["mrr"], (1 + 0.5 + 0.25) / 4)
        self.assertEqual(posicao_correta(["N02", "N01"], "N01"), 2)
        self.assertIsNone(posicao_correta(["N02"], "N01"))

    def test_rejeita_posicoes_invalidas_e_bateria_vazia(self):
        for posicoes in ([], [0], [-1], [True], [1.5]):
            with self.subTest(posicoes=posicoes), self.assertRaises(ValueError):
                calcular_metricas(posicoes)


class TestDados(unittest.TestCase):
    def test_acervo_e_gabarito_previo(self):
        acervo, consultas = carregar_dados()
        self.assertEqual([q["esperado"] for q in consultas],
                         ["N01", "N02", "N03", "N04", "N05", "N06", "N09", "N11", "N08"])
        self.assertEqual(len({n["assunto"] for n in acervo}), 4)

    def test_rejeita_id_duplicado_e_palavra_repetida(self):
        acervo, consultas = carregar_dados()
        repetido = copy.deepcopy(acervo)
        repetido[1]["id"] = repetido[0]["id"]
        with self.assertRaises(ValueError):
            validar_dados(repetido, consultas)
        consultas[0]["texto"] += " teletrabalho"
        with self.assertRaises(ValueError):
            validar_dados(acervo, consultas)

    def test_assinatura_detecta_mudanca_do_gabarito(self):
        acervo, consultas = carregar_dados()
        antes = assinatura({"acervo": acervo, "consultas": consultas})
        consultas[0]["esperado"] = "N02"
        self.assertNotEqual(antes, assinatura({"acervo": acervo, "consultas": consultas}))

    def test_prefixos_diferentes_para_documentos_e_perguntas(self):
        self.assertEqual(prefixar_e5(["texto"], consulta=False), ["passage: texto"])
        self.assertEqual(prefixar_e5(["texto"], consulta=True), ["query: texto"])


@unittest.skipUnless(importlib.util.find_spec("chromadb"), "ChromaDB não instalado")
class TestPersistencia(unittest.TestCase):
    def test_reabertura_cosseno_filtro_e_isolamento_de_modelos(self):
        acervo, _ = carregar_dados()
        # Vetores controlados só neste teste; nunca entram na medição dos modelos.
        vetores = [[0.0, 1.0] for _ in acervo]
        vetores[7] = [1.0, 0.0]
        with tempfile.TemporaryDirectory() as tmp:
            pasta = Path(tmp)
            colecao = abrir_colecao(pasta, acervo, "modelo_teste_a", 2)
            indexar(colecao, acervo, vetores)
            indexar(colecao, acervo, vetores)
            reaberta = abrir_colecao(pasta, acervo, "modelo_teste_a", 2)
            self.assertEqual(reaberta.count(), 12)
            ranking = buscar(reaberta, [1.0, 0.0])
            self.assertEqual(ranking[0]["id"], "N08")
            self.assertAlmostEqual(ranking[0]["similaridade"], 1.0, places=5)
            self.assertEqual(buscar_por_numero(reaberta, {
                "tipo": "resolucao", "numero": "204", "ano": 2026,
            }), ["N08"])
            self.assertEqual(buscar_por_numero(reaberta, {
                "tipo": "resolucao", "numero": "204", "ano": 2025,
            }), [])
            # Outro processo confirma leitura do disco sem aproveitar o cache do cliente.
            codigo = (
                "import json, sys; from pathlib import Path; "
                "from dados import carregar_dados; "
                "from banco_vetorial import abrir_colecao; "
                "acervo, _ = carregar_dados(); "
                "c = abrir_colecao(Path(sys.argv[1]), acervo, 'modelo_teste_a', 2); "
                "print(json.dumps({'quantidade': c.count(), 'texto': c.get(ids=['N08'])['documents'][0]}))"
            )
            saida = subprocess.check_output(
                [sys.executable, "-c", codigo, str(pasta)], text=True,
                env={**os.environ, "PYTHONPATH": str(Path(__file__).resolve().parent)},
            )
            persistido = json.loads(saida)
            self.assertEqual(persistido["quantidade"], 12)
            self.assertEqual(persistido["texto"], acervo[7]["texto"])
            outro = abrir_colecao(pasta, acervo, "modelo_teste_b", 2)
            self.assertNotEqual(reaberta.name, outro.name)
            self.assertEqual(outro.count(), 0)


if __name__ == "__main__":
    unittest.main()
