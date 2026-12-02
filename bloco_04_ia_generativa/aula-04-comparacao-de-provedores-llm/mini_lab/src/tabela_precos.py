"""
Tabela de Preços de Provedores de Inferência LLM

Armazena os preços de referência por milhão de tokens (1M = 1.000.000 tokens)
para entrada (prompt) e saída (completion), permitindo calcular com precisão
o custo financeiro em dólares (US$) de cada chamada à API.
"""

from typing import Dict, Any, Optional

# Preços oficiais em US$ por 1.000.000 tokens
TABELA_PRECOS: Dict[str, Dict[str, Any]] = {
    # Provedor Groq (LPUs especializadas de ultra-velocidade)
    "groq_llama3_8b": {
        "provedor": "Groq",
        "modelo": "llama-3.1-8b-instant",
        "input_por_1m": 0.05,    # US$ 0.05 / 1M tokens
        "output_por_1m": 0.08,   # US$ 0.08 / 1M tokens
        "descricao": "Groq - Llama 3.1 8B Instant (Ultra-rápido)"
    },
    "groq_llama3_70b": {
        "provedor": "Groq",
        "modelo": "llama-3.3-70b-versatile",
        "input_por_1m": 0.59,
        "output_por_1m": 0.79,
        "descricao": "Groq - Llama 3.3 70B Versatile"
    },
    # Provedor OpenAI (Frontier e modelos compactos)
    "openai_gpt4o_mini": {
        "provedor": "OpenAI",
        "modelo": "gpt-4o-mini",
        "input_por_1m": 0.15,    # US$ 0.15 / 1M tokens
        "output_por_1m": 0.60,   # US$ 0.60 / 1M tokens
        "descricao": "OpenAI - GPT-4o Mini"
    },
    "openai_gpt4o": {
        "provedor": "OpenAI",
        "modelo": "gpt-4o",
        "input_por_1m": 2.50,
        "output_por_1m": 10.00,
        "descricao": "OpenAI - GPT-4o (Frontier)"
    },
    # Provedores via Roteador Hugging Face (Servindo Llama-3.1-8B-Instruct)
    "hf_novita": {
        "provedor": "Hugging Face (Novita)",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:novita",
        "input_por_1m": 0.02,    # US$ 0.02 / 1M tokens
        "output_por_1m": 0.05,   # US$ 0.05 / 1M tokens
        "descricao": "HF Router - Llama 3.1 8B via Novita"
    },
    "hf_deepinfra": {
        "provedor": "Hugging Face (DeepInfra)",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:deepinfra",
        "input_por_1m": 0.02,
        "output_por_1m": 0.05,
        "descricao": "HF Router - Llama 3.1 8B via DeepInfra"
    },
    "hf_nscale": {
        "provedor": "Hugging Face (NScale)",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:nscale",
        "input_por_1m": 0.06,
        "output_por_1m": 0.06,
        "descricao": "HF Router - Llama 3.1 8B via NScale"
    },
    "hf_cheapest": {
        "provedor": "Hugging Face (:cheapest)",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:cheapest",
        "input_por_1m": 0.02,
        "output_por_1m": 0.05,
        "descricao": "HF Router - Roteamento dinâmico pelo menor preço"
    },
    "hf_fastest": {
        "provedor": "Hugging Face (:fastest)",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:fastest",
        "input_por_1m": 0.05,
        "output_por_1m": 0.08,
        "descricao": "HF Router - Roteamento dinâmico pelo menor tempo"
    },
}


def calcular_custo_chamada(
    chave_tabela: str,
    tokens_prompt: int,
    tokens_saida: int,
) -> float:
    """
    Calcula o custo financeiro total em dólares (US$) de uma requisição.
    
    Fórmula:
    Custo = (tokens_prompt * preco_input + tokens_saida * preco_output) / 1.000.000
    """
    info = TABELA_PRECOS.get(chave_tabela)
    if not info:
        # Fallback genérico para Llama-8B se não encontrado
        preco_in = 0.05
        preco_out = 0.08
    else:
        preco_in = info["input_por_1m"]
        preco_out = info["output_por_1m"]

    custo_in = (tokens_prompt * preco_in) / 1_000_000.0
    custo_out = (tokens_saida * preco_out) / 1_000_000.0
    return custo_in + custo_out


def obter_info_preco(chave_tabela: str) -> Optional[Dict[str, Any]]:
    """Retorna os metadados de preço de um provedor específico."""
    return TABELA_PRECOS.get(chave_tabela)
