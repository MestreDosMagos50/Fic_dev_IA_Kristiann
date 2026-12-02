"""Testes de cálculos, avaliação e barreira sem chamar a API."""
import unittest
from types import SimpleNamespace
from langchain_core.messages import AIMessage, ToolMessage
from pydantic import ValidationError
from agente import motivo_recusa, fundamentos
from ferramentas import FERRAMENTAS, calcular_taxa
from avaliacao import conferir, normalizar

class Testes(unittest.TestCase):
    def test_calculos(self):
        self.assertEqual(FERRAMENTAS[1].invoke({"data_inicio":"2026-11-25","dias":10}),"2026-12-05")
        self.assertIn('"156.00"',calcular_taxa.invoke({"valor_base":"150","meses_atraso":2}))
        with self.assertRaises(ValidationError): calcular_taxa.invoke({"valor_base":-1,"meses_atraso":-1})
    def test_grafia(self):
        self.assertIn("2026-12-05",normalizar("**05/12/2026**"))
        self.assertEqual(normalizar("dez dias"),"10 dias")
        caso={"ferramentas":["calcular_taxa"],"valor":"1040.00"}
        self.assertTrue(conferir(caso,"Total R$ 1.040,00",["calcular_taxa"])["resposta_correta"])
        self.assertFalse(conferir(caso,"Total R$ 104,00",["calcular_taxa"])["resposta_correta"])
    def test_fundamento(self):
        a={"valor_base":100,"meses_atraso":2}
        self.assertIsNone(motivo_recusa(a,"Taxa R$ 100,00, 2 meses",[],"conservadora"))
        self.assertIsNotNone(motivo_recusa(a,"Protocolo 100/2026, 2 meses",[],"conservadora"))
        self.assertIsNotNone(motivo_recusa(a,"Taxa R$ 100,00",[],"conservadora"))
    def test_origem(self):
        a={"valor_base":100,"meses_atraso":2}
        chamada=AIMessage(content="",tool_calls=[{"name":"consultar_regra","args":{"servico":"certidao"},"id":"abc","type":"tool_call"}])
        resposta=ToolMessage(content='{"taxa_base":"100.00"}', name="consultar_regra",tool_call_id="abc")
        self.assertIsNone(motivo_recusa(a,"Atualize certidão, 2 meses",[chamada,resposta],"origem"))
        self.assertIsNotNone(motivo_recusa(a,"Atualize certidão, 2 meses",[resposta],"origem"))
        self.assertIsNotNone(motivo_recusa(a,"Atualize certidão, 2 meses",[chamada,resposta],"conservadora"))
if __name__=="__main__": unittest.main()
