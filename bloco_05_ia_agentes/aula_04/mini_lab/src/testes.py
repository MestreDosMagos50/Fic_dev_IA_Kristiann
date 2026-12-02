"""Verificações locais das barreiras, sem chamadas à API."""
import unittest
from types import SimpleNamespace
from pydantic import ValidationError
from equipe import criar_guardrail, conferir_nota
from esquemas import NotaTecnica
from avaliacao import avaliar

def nota():
    return NotaTecnica(sintese="Minuta", valor_referencia=60375,
        valor_contratado=56000, economia=4375, paginas=175000,
        dotacao_disponivel=None, analise_tecnica="GED",
        analise_financeira="Conferir dotação", analise_documental="Conferir contrato",
        recomendacao="Revisão humana", pontos_atencao=[])

class TestBarreiras(unittest.TestCase):
    def test_fonte_correta(self):
        self.assertTrue(conferir_nota(nota())[0])
    def test_valor_adulterado(self):
        n = nota(); n.valor_referencia = 160375
        self.assertFalse(conferir_nota(n)[0])
    def test_valores_invertidos(self):
        n = nota(); n.valor_referencia, n.valor_contratado = 56000, 60375
        self.assertFalse(conferir_nota(n)[0])
    def test_dotacao_inventada(self):
        n = nota(); n.dotacao_disponivel = 56000
        self.assertFalse(conferir_nota(n)[0])
    def test_ausencia_estrutura(self):
        eventos = []
        self.assertFalse(criar_guardrail(eventos)(SimpleNamespace(pydantic=None, raw=""))[0])
        self.assertEqual(len(eventos), 1)
    def test_moeda_adulterada_na_narrativa(self):
        n = nota(); n.sintese = "Custo de R$ 160.375,00"
        self.assertFalse(conferir_nota(n)[0])
    def test_referencias_legais_nao_sao_moeda(self):
        n = nota(); n.sintese = "Lei 14.133/2021 e prazo de 20/07/2026."
        self.assertTrue(conferir_nota(n)[0])
    def test_nan_rejeitado(self):
        with self.assertRaises(ValidationError):
            NotaTecnica.model_validate({**nota().model_dump(), "economia": float("nan")})
    def test_rubrica_cobertura_nao_e_fidelidade(self):
        self.assertEqual(avaliar("texto vazio")["nota"], 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
