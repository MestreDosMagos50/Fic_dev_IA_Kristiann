"""Parte 1 (item 3) — Os modos de falha da Seção 7, provocados.

Equivalente ao exemplo05.py da aula:
    Bloco 1 — importações da versão 0.x que não existem mais no 1.x
    Bloco 2 — parâmetros descartados/traduzidos em silêncio (temperature, max_tokens)
    Bloco 3 — tokens que a abstração acrescenta ao declarar o esquema
    Bloco 4 — variação de estrutura do JSON sem esquema declarado

Os blocos 1 e 2 rodam SEM chave (inspecionam o payload localmente);
os blocos 3 e 4 precisam de OPENAI_API_KEY.

Execução:
    python src/parte1_modos_falha.py
"""
from __future__ import annotations

import importlib
import json
import os
from collections import Counter
from typing import Literal

from pydantic import BaseModel
from langchain.chat_models import init_chat_model
from langchain_core.callbacks import get_usage_metadata_callback
from langchain_core.messages import HumanMessage
from langchain_core.output_parsers import JsonOutputParser

from config import MODELO


def bloco1_importacoes() -> None:
    print("== Bloco 1 — vocabulário da versão 0.x")
    for modulo, simbolo in [("langchain.agents", "initialize_agent"),
                            ("langchain.agents", "AgentExecutor"),
                            ("langchain.agents", "create_tool_calling_agent"),
                            ("langchain.chains", "LLMChain")]:
        try:
            getattr(importlib.import_module(modulo), simbolo)
            print(f"  {modulo}.{simbolo}: ainda existe")
        except (AttributeError, ModuleNotFoundError) as e:
            print(f"  {modulo}.{simbolo}: {type(e).__name__} — {e}")


def bloco2_parametros() -> None:
    print("\n== Bloco 2 — o que de fato vai para a API")
    modelo = init_chat_model(MODELO, model_provider="openai",
                             api_key=os.getenv("OPENAI_API_KEY") or "sk-inspecao-local",
                             temperature=0.3, max_tokens=500)
    payload = modelo._get_request_payload([HumanMessage("teste")])
    payload.pop("messages", None)
    print(f"  pedido no código : temperature=0.3, max_tokens=500")
    print(f"  enviado à API    : {payload}")
    print(f"  atributo temperature no objeto: {modelo.temperature}")
    if "temperature" not in payload:
        print("  >>> temperature foi DESCARTADO em silêncio; max_tokens foi traduzido "
              "para max_completion_tokens.")


class Classificacao(BaseModel):
    prioridade: Literal["alta", "media", "baixa"]


def bloco3_tokens_abstracao(modelo) -> None:
    print("\n== Bloco 3 — tokens acrescentados pelo esquema declarado")
    pedido = [HumanMessage("Classifique a prioridade (alta, media ou baixa): "
                           "mandado judicial com prazo de 48 horas.")]
    with get_usage_metadata_callback() as cb:
        modelo.invoke(pedido)
    sem = sum(v["input_tokens"] for v in cb.usage_metadata.values())
    with get_usage_metadata_callback() as cb:
        modelo.with_structured_output(Classificacao).invoke(pedido)
    com = sum(v["input_tokens"] for v in cb.usage_metadata.values())
    print(f"  tokens de entrada sem esquema: {sem}")
    print(f"  tokens de entrada com esquema: {com} (+{com - sem} que a abstração acrescenta)")


def bloco4_variacao_estrutura(modelo, n: int = 5) -> None:
    print("\n== Bloco 4 — variação de estrutura sem esquema declarado")
    texto = ("Pregão Eletrônico nº 12/2026, aberto em 05/05/2026, para aquisição de material de "
             "expediente, valor estimado R$ 8.430,00; documentos de habilitação até 20/05/2026.")
    pedidos = {
        "pedido simples": f"Devolva JSON com as chaves numero e data. Texto: {texto}",
        "pedido ambíguo": f"Extraia as informações importantes em JSON. Texto: {texto}",
    }
    cadeia = modelo | JsonOutputParser()
    for rotulo, p in pedidos.items():
        estruturas, invalidos = Counter(), 0
        for _ in range(n):
            try:
                saida = cadeia.invoke(p)
                estruturas[json.dumps(sorted(saida) if isinstance(saida, dict) else type(saida).__name__)] += 1
            except Exception:
                invalidos += 1
        print(f"  {rotulo}: {len(estruturas)} estrutura(s) distinta(s) em {n} execuções, "
              f"{invalidos} JSON inválido")
        for est, qtd in estruturas.most_common():
            print(f"       {qtd}x chaves: {est}")


def main() -> None:
    bloco1_importacoes()
    bloco2_parametros()
    if not os.getenv("OPENAI_API_KEY", "").strip():
        print("\n(Blocos 3 e 4 exigem OPENAI_API_KEY no .env.)")
        return
    modelo = init_chat_model(MODELO, model_provider="openai", timeout=60, max_retries=1)
    bloco3_tokens_abstracao(modelo)
    bloco4_variacao_estrutura(modelo)


if __name__ == "__main__":
    main()
