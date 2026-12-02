"""Configuração comum do Mini LAB da Aula 02 (LangChain).

Centraliza o modelo de referência, os preços e o carregamento do .env para que
as três implementações rodem exatamente com o mesmo modelo e a mesma conta.
"""
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent.parent
load_dotenv(RAIZ / ".env")

DADOS = RAIZ / "dados" / "documentos_setor.jsonl"
RESULTADOS = RAIZ / "resultados"
RESULTADOS.mkdir(exist_ok=True)

# Modelo de referência do curso (pode ser sobrescrito por variável de ambiente).
MODELO = os.getenv("MODELO_REFERENCIA", "gpt-5.6-luna")

# Preços em US$ por 1 milhão de tokens.
# Para o gpt-5.6-luna, derivados da própria tabela da aula (Seção 6.2):
#   6.621 entrada + 1.913 saída = US$ 0,00362  e  saída = 6 x entrada
#   => US$ 0,20 / 1M entrada e US$ 1,20 / 1M saída.
# Confira na página oficial de preços antes de usar em relatório definitivo.
PRECOS = {
    "gpt-5.6-luna": (0.20, 1.20),
    "gpt-5.6-mini": (0.20, 1.20),
    "gpt-4.1-mini": (0.40, 1.60),
    "gpt-4o-mini": (0.15, 0.60),
}

# Volume mensal real estimado do setor (documentos/mês) — usado na Parte 4.
VOLUME_MENSAL = int(os.getenv("VOLUME_MENSAL", "5000"))


def custo(modelo: str, entrada: int, saida: int) -> float:
    """Custo em US$ a partir do consumo medido."""
    p_in, p_out = PRECOS.get(modelo, PRECOS["gpt-5.6-luna"])
    return entrada * p_in / 1_000_000 + saida * p_out / 1_000_000


def exigir_chave(nome: str = "OPENAI_API_KEY") -> str:
    valor = os.getenv(nome, "").strip()
    if not valor:
        raise SystemExit(f"Defina {nome} no arquivo .env (veja .env.example).")
    return valor
