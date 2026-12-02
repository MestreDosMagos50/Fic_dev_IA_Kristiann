"""Percursos do painel guiado com Streamlit AppTest e demonstrações locais."""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from demonstracao import carregar, demonstrar_atendimento, revisar_demonstracao


class DemonstracaoTest(unittest.TestCase):
    def test_oito_casos_sem_modelo_e_encadeamento_pela_fonte(self):
        for consulta in carregar("consultas.json", "consultas"):
            dado = demonstrar_atendimento(consulta["id"])
            self.assertEqual(dado["chamadas_modelo"], 0)
            self.assertFalse(dado["ia_executada"])
            self.assertIsNone(dado["tokens_entrada"])
        dado = demonstrar_atendimento("Q05")
        protocolo, calendario = dado["ferramentas"]
        self.assertEqual(calendario["argumentos"]["data_inicial"], protocolo["resultado"]["ultima_movimentacao"])
        self.assertIn("11/08/2026", dado["resposta"])
        self.assertEqual(len(demonstrar_atendimento("Q08")["ferramentas"]), 0)

    def test_revisao_preparada_recusa_texto_alterado(self):
        minuta = carregar("minutas.json", "minutas")[0]
        with self.assertRaises(ValueError):
            revisar_demonstracao(minuta["texto"] + " Texto novo.", minuta["tipo"])

    def test_sugestoes_preservam_merito_e_dados_para_conferencia(self):
        minutas = carregar("minutas.json", "minutas")
        vistos = []
        revisao, medidas = revisar_demonstracao(minutas[0]["texto"], minutas[0]["tipo"], ao_chamar_ferramenta=vistos.append)
        self.assertIn("123.456.789-00", revisao.texto_revisado)
        self.assertEqual(len(vistos), 3)
        self.assertEqual(medidas["modo"], "demonstracao_local")
        revisao, _ = revisar_demonstracao(minutas[2]["texto"], minutas[2]["tipo"])
        self.assertIn("foi indeferido", revisao.texto_revisado)
        self.assertIn("[informar a norma", revisao.texto_revisado)


class PainelTest(unittest.TestCase):
    def setUp(self):
        self.temporario = tempfile.TemporaryDirectory()
        self.pasta = Path(self.temporario.name)
        (self.pasta / "resultados").mkdir()
        # Apenas a persistência da interface é redirecionada; os dados de
        # demonstração já foram importados do diretório real acima.
        self.config = patch("config.BASE", self.pasta)
        self.config.start()

    def tearDown(self):
        self.config.stop()
        self.temporario.cleanup()

    def abrir(self):
        from streamlit.testing.v1 import AppTest
        return AppTest.from_file(str(Path(__file__).parent / "painel.py"), default_timeout=20).run()

    def clicar(self, app, rotulo):
        next(b for b in app.button if b.label == rotulo).click().run()
        self.assertEqual(len(app.exception), 0)

    def secao(self, app, nome):
        app.radio(key="secao").set_value(nome).run()
        self.assertEqual(len(app.exception), 0)

    def test_percurso_guiado_salva_rotulo_demo_e_abre_resultado(self):
        app = self.abrir()
        self.clicar(app, "Começar exemplo guiado")
        self.assertEqual(app.session_state["caso"], "Q05")
        self.assertEqual(app.session_state["passo_demo"], 0)
        self.clicar(app, "Próxima etapa")
        self.clicar(app, "Próxima etapa")
        self.assertIn("11/08/2026", app.success[0].value)
        self.clicar(app, "Salvar esta demonstração")
        arquivo = next((self.pasta / "resultados/interface").glob("*.json"))
        dado = json.loads(arquivo.read_text())
        self.assertEqual(dado["modo"], "demonstracao_local")
        self.assertFalse(dado["ia_executada"])
        self.secao(app, "5 · Resultados")
        self.assertEqual(len(app.get("download_button")), 1)

    def test_fontes_e_privacidade_com_consultas_locais(self):
        app = self.abrir()
        self.secao(app, "1 · Fontes e ferramentas")
        self.clicar(app, "Consultar esta fonte")
        self.assertIn("Aguardando documentação", app.success[0].value)
        self.secao(app, "3 · Verificações")
        self.clicar(app, "Ver como o texto é protegido")
        self.assertIn("2026005678", app.code[0].value)
        self.assertNotIn("123.456.789-00", app.code[0].value)
        self.clicar(app, "Simular uma falha")
        self.assertIn("Não foi possível", app.error[0].value)

    def test_revisor_edicao_sobrevive_navegacao_e_exige_conferencia(self):
        app = self.abrir()
        self.secao(app, "4 · Revisor de minutas")
        self.clicar(app, "Carregar minuta de exemplo")
        self.clicar(app, "Revisar")
        self.assertTrue(app.get("download_button")[0].proto.disabled)
        app.text_area(key="texto_conferido").input("Texto ajustado por mim.").run()
        app.checkbox(key="conferencia").check().run()
        self.assertFalse(app.get("download_button")[0].proto.disabled)
        self.secao(app, "1 · Fontes e ferramentas")
        self.secao(app, "4 · Revisor de minutas")
        self.assertEqual(app.text_area(key="texto_conferido").value, "Texto ajustado por mim.")
        self.assertTrue(app.get("download_button")[0].proto.disabled)
        app.text_area(key="texto_conferido").input("Outro ajuste.").run()
        self.assertFalse(app.checkbox(key="conferencia").value)
        arquivo = next((self.pasta / "resultados/interface").glob("*.json"))
        self.assertNotIn("123.456.789-00", arquivo.read_text())
        self.assertEqual(json.loads(arquivo.read_text())["conferencia_humana"], "pendente")
        botao = next(b for b in app.button if b.label == "Salvar conferência das faltas")
        self.assertTrue(botao.disabled)
        chaves = [r.key for r in app.radio if r.key and r.key.startswith("falta_")]
        for indice, chave in enumerate(chaves):
            app.radio(key=chave).set_value("Deixou passar" if indice == 0 else "Apontou").run()
        self.clicar(app, "Salvar conferência das faltas")
        registros = [json.loads(p.read_text()) for p in (self.pasta / "resultados/interface").glob("*.json")]
        conferencia = next(r for r in registros if r["status"] == "faltas_conferidas")
        self.assertEqual(conferencia["apontadas"], 3)
        self.assertEqual(conferencia["deixadas_passar"], 1)
        self.assertEqual(conferencia["modo"], "demonstracao_local")

    def test_trocar_modo_nao_reaproveita_revisao_demo_como_ia(self):
        app = self.abrir()
        self.secao(app, "4 · Revisor de minutas")
        self.clicar(app, "Carregar minuta de exemplo")
        self.clicar(app, "Revisar")
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}):
            app.radio(key="modo_painel").set_value("OpenAI").run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.get("download_button")), 0)
        self.assertNotIn("resultado", app.session_state)

    def test_openai_sem_configuracao_nao_faz_chamada(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}), patch("assistente.executar") as executar:
            app = self.abrir()
            app.radio(key="modo_painel").set_value("OpenAI").run()
            self.secao(app, "2 · Atendimento")
            botao = next(b for b in app.button if b.label == "Consultar com OpenAI")
            self.assertTrue(botao.disabled)
            executar.assert_not_called()

    def test_falha_de_api_e_exibida_e_gravada_sem_falso_sucesso(self):
        import importlib.util
        from auditoria import falha
        original = importlib.util.find_spec
        def dependencias(nome, *args, **kwargs):
            return object() if nome in {"agno", "openai"} else original(nome, *args, **kwargs)
        with patch.dict(os.environ, {"OPENAI_API_KEY": "chave-ficticia-para-teste"}), \
             patch("importlib.util.find_spec", side_effect=dependencias), \
             patch("assistente.executar", return_value=(falha(ConnectionError()), None)) as executar:
            app = self.abrir()
            app.radio(key="modo_painel").set_value("OpenAI").run()
            self.secao(app, "2 · Atendimento")
            self.clicar(app, "Consultar com OpenAI")
            executar.assert_called_once()
            self.assertIn("Não foi possível", app.error[0].value)
            caminho = next((self.pasta / "resultados/interface").glob("*.json"))
            dado = json.loads(caminho.read_text())
            self.assertEqual(dado["status"], "erro")
            self.assertIsNone(dado["ia_executada"])
            self.assertIsNone(dado["custo_estimado_usd"])
            self.assertNotIn("chave-ficticia", caminho.read_text())

    def test_todas_as_secoes_abrem_incluindo_resultados_vazios(self):
        app = self.abrir()
        for nome in ["2 · Atendimento", "3 · Verificações", "4 · Revisor de minutas", "5 · Resultados", "Como executar", "Comece aqui"]:
            self.secao(app, nome)


if __name__ == "__main__":
    unittest.main(verbosity=2)
