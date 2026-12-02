"""Desafio opcional — temperature=0.2 e a garantia de que nenhuma configuração some.

1. Constrói o modelo com temperature=0.2 e confere `_default_params`.
2. Propõe uma guarda para produção: `modelo_conferido()` compara o que foi
   pedido com o payload que realmente seria enviado e FALHA ALTO se algo sumiu.

Roda sem chave (só inspeciona o payload localmente).

Execução:
    python src/desafio_temperature.py
"""
from __future__ import annotations

import os

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage

from config import MODELO

# Traduções legítimas que o framework faz (nome pedido -> nome enviado).
TRADUCOES = {"max_tokens": "max_completion_tokens"}


class ConfiguracaoDescartada(RuntimeError):
    pass


def modelo_conferido(modelo_id: str, provedor: str = "openai", **params):
    """Cria o modelo e garante que cada parâmetro pedido chegou ao payload."""
    modelo = init_chat_model(modelo_id, model_provider=provedor,
                             api_key=os.getenv("OPENAI_API_KEY") or "sk-inspecao-local", **params)
    payload = modelo._get_request_payload([HumanMessage("conferência")])
    perdidos = {k: v for k, v in params.items()
                if k not in ("timeout", "max_retries", "api_key", "base_url")
                and payload.get(TRADUCOES.get(k, k)) != v}
    if perdidos:
        raise ConfiguracaoDescartada(
            f"Parâmetros pedidos e NÃO enviados a {modelo_id}: {perdidos}. "
            f"Payload efetivo: { {k: v for k, v in payload.items() if k != 'messages'} }")
    return modelo


def main() -> None:
    m = init_chat_model(MODELO, model_provider="openai",
                        api_key=os.getenv("OPENAI_API_KEY") or "sk-inspecao-local", temperature=0.2)
    print(f"Pedido: temperature=0.2 em {MODELO}")
    print(f"  m.temperature     = {m.temperature}")
    print(f"  m._default_params = {m._default_params}")
    print(f"  chegou ao modelo? {'SIM' if 'temperature' in m._default_params else 'NÃO — descartado em silêncio'}")

    print("\nCom a guarda de produção:")
    try:
        modelo_conferido(MODELO, temperature=0.2, max_tokens=500)
        print("  configuração íntegra")
    except ConfiguracaoDescartada as e:
        print(f"  ConfiguracaoDescartada: {e}")


if __name__ == "__main__":
    main()
