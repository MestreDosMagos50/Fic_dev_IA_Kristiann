"""Parte 1 (item 2) — A mesma pergunta a destinos diferentes, mudando só a linha do modelo.

Equivalente ao exemplo01.py da aula. Destinos sem chave no .env são pulados.

Execução:
    python src/parte1_destinos.py
"""
from __future__ import annotations

import os
import time

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage

import config  # noqa: F401  (carrega o .env)

PERGUNTA = ("Em uma frase: qual lei federal rege as licitações e contratos "
            "administrativos no Brasil desde 2021?")

DESTINOS = [
    ("OpenAI · gpt-5.6-luna", "gpt-5.6-luna", "openai", "OPENAI_API_KEY", {}),
    ("Groq · gpt-oss-20b", "openai/gpt-oss-20b", "groq", "GROQ_API_KEY",
     {"timeout": 45, "max_retries": 0}),
    ("Hugging Face · gpt-oss-20b", "openai/gpt-oss-20b:cheapest", "openai", "HF_TOKEN",
     {"base_url": "https://router.huggingface.co/v1", "timeout": 60, "max_retries": 0}),
]


def main() -> None:
    print(f"{'Destino':<28} {'Tempo':>8} {'Entrada':>8} {'Saída':>7}  Resposta")
    for rotulo, modelo_id, provedor, var_chave, extra in DESTINOS:
        chave = os.getenv(var_chave, "").strip()
        if not chave:
            print(f"{rotulo:<28} {'—':>8} {'—':>8} {'—':>7}  (sem {var_chave} no .env)")
            continue
        try:
            # A ÚNICA linha que muda entre destinos:
            modelo = init_chat_model(modelo_id, model_provider=provedor, api_key=chave, **extra)

            # Chamada de aquecimento, descartada da medição: a primeira conexão do
            # processo paga o handshake TLS e distorce a latência (Seção 2.2).
            modelo.invoke([HumanMessage("ok")])

            inicio = time.perf_counter()
            r = modelo.invoke([HumanMessage(PERGUNTA)])
            dt = time.perf_counter() - inicio
            u = r.usage_metadata or {}
            print(f"{rotulo:<28} {dt:>7.2f}s {u.get('input_tokens', 0):>8} "
                  f"{u.get('output_tokens', 0):>7}  {str(r.content).strip()[:90]}")
        except Exception as e:
            print(f"{rotulo:<28} {'erro':>8} {'':>8} {'':>7}  {type(e).__name__}: {str(e)[:90]}")


if __name__ == "__main__":
    main()
