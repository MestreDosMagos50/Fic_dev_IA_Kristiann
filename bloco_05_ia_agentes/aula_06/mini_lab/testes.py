"""Testes offline de cálculos, privacidade, falhas e percurso do formulário.

Os dublês testam a fronteira da aplicação, não o comportamento do modelo.
O teste com PIIDetectionGuardrail real é pulado se Agno estiver ausente.
"""
import importlib.util
import json
import unittest
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from auditoria import MENSAGEM_ERRO, mensagem_segura, projecao, registro
from executar import encadeamento
from ferramentas import calcular_atualizacao_debito, calcular_prazo, consultar_manual_setor, consultar_protocolo
from ferramentas_redacao import FERRAMENTAS, medir_legibilidade, verificar_dados_pessoais
from privacidade import proteger, restaurar, sanear
from revisor import Revisao, RevisaoIndisponivel, revisar


def saida_teste(status="completed", conteudo=None):
    metricas = NS(input_tokens=100, output_tokens=20)
    return NS(status=status, content=conteudo or Revisao(texto_revisado="Texto revisado.", alteracoes=[], avisos=["Informar o prazo."]),
              metrics=metricas, messages=[NS(role="assistant", metrics=metricas)],
              tools=[NS(tool_name=f.__name__, tool_args={}, result="conferido") for f in FERRAMENTAS])


class FerramentasTest(unittest.TestCase):
    def test_prazo_encadeado(self):
        protocolo = json.loads(consultar_protocolo("2026009012"))
        prazo = json.loads(calcular_prazo(protocolo["ultima_movimentacao"], 15))
        self.assertEqual(prazo["vencimento"], "2026-08-11")
        self.assertIn("feriados", prazo["ressalva"])

    def test_prazo_corrido_exclui_inicio(self):
        self.assertEqual(json.loads(calcular_prazo("2026-03-14", 20, False))["vencimento"], "2026-04-03")

    def test_data_e_intervalos_invalidos(self):
        for data, dias in [("2026-02-30", 1), ("20260721", 15), ("2026-07-21", -1), ("2026-07-21", True), ("2026-07-21", 9999)]:
            with self.subTest(data=data, dias=dias):
                self.assertIn("erro", json.loads(calcular_prazo(data, dias)))

    def test_calendario_limite(self):
        self.assertIn("erro", json.loads(calcular_prazo("9999-12-31", 1)))

    def test_nao_fabrica_protocolo_ou_regra(self):
        self.assertIn("erro", json.loads(consultar_protocolo("9999999999")))
        self.assertIn("erro", json.loads(consultar_manual_setor("assunto inexistente")))

    def test_parcelas_conferem_ate_centavos(self):
        from decimal import Decimal
        dados = json.loads(calcular_atualizacao_debito(4800, 5))
        self.assertEqual(dados["total"], "5244.76")
        self.assertEqual(Decimal(dados["total"]), sum(Decimal(dados[k]) for k in ("corrigido", "juros", "multa")))

    def test_sem_atraso_sem_multa(self):
        dados = json.loads(calcular_atualizacao_debito(4800, 0))
        self.assertEqual(dados["total"], "4800.00")
        self.assertEqual(dados["multa"], "0.00")

    def test_nao_aceita_nan_infinito_ou_meses_fracionarios(self):
        for principal, meses in [(float("nan"), 1), (float("inf"), 1), (-1, 1), (4800, 1.5), (4800, -1), (True, 1)]:
            self.assertIn("erro", json.loads(calcular_atualizacao_debito(principal, meses)))


class PrivacidadeTest(unittest.TestCase):
    def test_mascara_cpf_preserva_protocolo(self):
        texto = "Protocolo 2026005678; CPF 123.456.789-00; CPF 12345678900."
        protegido, mapa = proteger(texto)
        self.assertNotIn("123.456.789-00", protegido)
        self.assertNotIn("12345678900", protegido)
        self.assertIn("2026005678", protegido)
        self.assertEqual(restaurar(protegido, mapa), texto)

    def test_mascara_telefone_email_rg(self):
        texto = "(65) 99999-1234; pessoa@example.org; 12.345.678-9"
        protegido, mapa = proteger(texto)
        self.assertEqual(len(mapa), 3)
        self.assertEqual(restaurar(protegido, mapa), texto)

    def test_registros_aninhados_sem_dados_pessoais(self):
        dados = sanear({"ferramentas": [{"argumentos": "CPF 123.456.789-00; 2026005678"}]})
        texto = json.dumps(dados)
        self.assertNotIn("123.456.789-00", texto)
        self.assertIn("2026005678", texto)

    def test_verificacao_nao_repete_valores(self):
        texto = verificar_dados_pessoais("CPF 123.456.789-00; protocolo 2026005678")
        self.assertNotIn("123.456.789-00", texto)
        self.assertEqual(json.loads(texto)["ocorrencias"], {"CPF": 1})

    @unittest.skipUnless(importlib.util.find_spec("agno"), "Agno ausente: instalação bloqueada por DNS")
    def test_configuracao_guardrail_real(self):
        from privacidade import guardrail
        filtro = guardrail()
        self.assertFalse(filtro.enable_phone_check)
        self.assertTrue(filtro.mask_pii)
        self.assertIn("CPF", filtro.custom_patterns)


class AuditoriaTest(unittest.TestCase):
    def test_erro_nao_vira_resposta_ao_cidadao(self):
        resposta = saida_teste("ERROR", "Detalhe técnico e CPF 123.456.789-00")
        self.assertEqual(mensagem_segura(resposta), MENSAGEM_ERRO)
        self.assertEqual(registro(resposta)["resposta"], MENSAGEM_ERRO)

    def test_falha_sem_consumo_nao_vira_custo_zero(self):
        resposta = NS(status="error", content="falha", metrics=None, tools=None, messages=None)
        dado = registro(resposta)
        self.assertIsNone(dado["custo_estimado_usd"])
        self.assertIsNone(dado["chamadas_modelo"])

    def test_projecao_exclui_falhas(self):
        dados = [{"status": "erro", "custo_estimado_usd": None}, {"status": "concluido", "custo_estimado_usd": 0.001}]
        self.assertAlmostEqual(projecao(dados)["custo_mensal_estimado_usd"], 4.4)
        self.assertIsNone(projecao(dados[:1])["custo_mensal_estimado_usd"])

    def test_ordem_nao_se_confunde_com_data_certa(self):
        chamada = lambda nome, id: {"id": id, "function": {"name": nome}}
        resposta = NS(tools=[NS(tool_name="calcular_prazo", tool_args={"data_inicial": "2026-07-21"})], messages=[
            NS(role="assistant", tool_calls=[chamada("consultar_protocolo", "a"), chamada("calcular_prazo", "b")])])
        dado = encadeamento(resposta)
        self.assertTrue(dado["todas_datas_corretas"])
        self.assertFalse(dado["ordem_comprovada"])
        resposta.messages = [NS(role="assistant", tool_calls=[chamada("consultar_protocolo", "a")]),
                             NS(role="tool", tool_call_id="a"),
                             NS(role="assistant", tool_calls=[chamada("calcular_prazo", "b")])]
        self.assertTrue(encadeamento(resposta)["ordem_comprovada"])

    def test_portabilidade_grava_argumentos_e_retorno(self):
        import tempfile
        from portabilidade import gravar_crewai, gravar_langchain
        mensagens = [NS(type="ai", tool_calls=[{"id": "a", "name": "consultar_protocolo", "args": {"numero": "2026005678"}}]),
                     NS(type="tool", tool_call_id="a", content="CPF 123.456.789-00, protocolo 2026005678")]
        with tempfile.TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "auditoria.json"
            dado = gravar_langchain({"messages": mensagens}, caminho)
            self.assertEqual(dado["ferramentas"][0]["argumentos"]["numero"], "2026005678")
            self.assertNotIn("123.456.789-00", caminho.read_text())
            conversas = [{"role": "assistant", "tool_calls": [{"id": "b", "function": {"name": "calcular_prazo", "arguments": '{"dias":15}'}}]},
                         {"role": "tool", "tool_call_id": "b", "content": "2026-08-11"}]
            dado = gravar_crewai(NS(tasks_output=[NS(messages=conversas)]), caminho)
            self.assertEqual(dado["tarefas"][0]["ferramentas"][0]["argumentos"]["dias"], 15)
            self.assertEqual(dado["tarefas"][0]["ferramentas"][0]["resultado"], "2026-08-11")

    def test_contagem_conferencia_nao_inventa_aprovacao(self):
        from conferir import resumir
        linhas = [{"conferencia_servidor": "sim", "agente_apontou": "sim"},
                  {"conferencia_servidor": "sim", "agente_apontou": "nao"},
                  {"conferencia_servidor": "pendente", "agente_apontou": "pendente"}]
        dado = resumir(linhas)
        self.assertEqual(dado["agente_apontou"], 1)
        self.assertEqual(dado["agente_deixou_passar"], 1)
        self.assertEqual(dado["pendentes"], 1)


class RevisorTest(unittest.TestCase):
    def test_legibilidade_vazia_e_frase_longa(self):
        self.assertEqual(json.loads(medir_legibilidade(""))["media"], 0)
        self.assertEqual(json.loads(medir_legibilidade("palavra " * 31))["longas"][0]["palavras"], 31)

    def test_validacao_antes_da_api(self):
        with self.assertRaises(ValueError):
            revisar(" ", "despacho")
        with self.assertRaises(ValueError):
            revisar("Texto", "tipo inexistente")

    def test_mascara_antes_modelo_e_restaura_localmente(self):
        class Agente:
            def run(self, pedido):
                assert "123.456.789-00" not in pedido
                assert "2026005678" in pedido
                return saida_teste(conteudo=Revisao(texto_revisado="Protocolo 2026005678, CPF ⟦CPF_1⟧.", alteracoes=[], avisos=["Conferir CPF."]))
        revisao, medidas = revisar("Protocolo 2026005678, CPF 123.456.789-00.", "despacho", agente=Agente())
        self.assertIn("123.456.789-00", revisao.texto_revisado)
        self.assertNotIn("123.456.789-00", json.dumps(medidas))

    def test_status_erro_interceptado(self):
        with self.assertRaises(RevisaoIndisponivel):
            revisar("Texto", "despacho", agente=NS(run=lambda p: saida_teste("error")))

    def test_contrato_invalido_interceptado(self):
        with self.assertRaises(RevisaoIndisponivel):
            revisar("Texto", "despacho", agente=NS(run=lambda p: saida_teste(conteudo="não é JSON")))

    def test_ferramenta_omitida_interceptada(self):
        resposta = saida_teste()
        resposta.tools = resposta.tools[:1]
        with self.assertRaises(RevisaoIndisponivel):
            revisar("Texto", "despacho", agente=NS(run=lambda p: resposta))

    def test_dado_pessoal_nao_suprimido_sem_decisao(self):
        with self.assertRaises(RevisaoIndisponivel):
            revisar("CPF 123.456.789-00.", "despacho", agente=NS(run=lambda p: saida_teste()))

    def test_progresso_por_eventos_e_falha_terminal(self):
        def evento(nome, **kwargs):
            return type(nome, (), kwargs)()
        saida = saida_teste()
        eventos = [evento("ModelRequestStartedEvent")]
        eventos += [evento("ToolCallStartedEvent", tool=NS(tool_name=f.__name__)) for f in FERRAMENTAS]
        eventos.append(evento("RunCompletedEvent", content=saida.content, metrics=saida.metrics))
        agente = NS(run=lambda *a, **k: iter(eventos))
        vistos = []
        revisao, medidas = revisar("Texto", "despacho", agente, vistos.append)
        self.assertEqual(len(vistos), 3)
        self.assertEqual(medidas["chamadas_modelo"], 1)
        eventos.insert(-1, evento("RunErrorEvent"))
        with self.assertRaises(RevisaoIndisponivel):
            revisar("Texto", "despacho", agente, vistos.append)


class FormularioTest(unittest.TestCase):
    def abrir(self):
        from streamlit.testing.v1 import AppTest
        return AppTest.from_file(str(Path(__file__).parent / "app_revisor.py"), default_timeout=20).run()

    def test_campo_vazio(self):
        app = self.abrir()
        app.button[0].click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn("Cole a minuta", app.error[0].value)

    def test_edicao_download_e_novo_envio_com_falha(self):
        revisao = Revisao(texto_revisado="Sugestão inicial.", alteracoes=[], avisos=["Informar prazo."])
        medidas = {"segundos": 1, "chamadas_modelo": 3, "tokens_entrada": 100, "tokens_saida": 20, "custo_estimado_usd": 0.001}
        with patch("revisor.revisar", return_value=(revisao, medidas)):
            app = self.abrir()
            app.text_area(key="minuta").input("Minuta original.")
            app.button[0].click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(app.text_area(key="texto_conferido").value, "Sugestão inicial.")
            self.assertTrue(app.get("download_button")[0].proto.disabled)
            app.text_area(key="texto_conferido").input("Texto ajustado pelo servidor.").run()
            app.checkbox(key="conferencia").check().run()
            self.assertFalse(app.get("download_button")[0].proto.disabled)
            self.assertEqual(app.session_state["texto_conferido"], "Texto ajustado pelo servidor.")
            app.text_area(key="texto_conferido").input("Novo ajuste.").run()
            self.assertFalse(app.checkbox(key="conferencia").value)
            self.assertTrue(app.get("download_button")[0].proto.disabled)
        with patch("revisor.revisar", side_effect=RevisaoIndisponivel(MENSAGEM_ERRO)):
            app.button[0].click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(len(app.get("download_button")), 0)
            self.assertIn(MENSAGEM_ERRO, app.error[0].value)


if __name__ == "__main__":
    unittest.main(verbosity=2)
