"""
Exemplo 04 - Descoberta Dinâmica de Provedores de Inferência via Roteador

Este script consulta em tempo real o endpoint /v1/models do roteador
da Hugging Face para identificar quais provedores de infraestrutura
(ex.: Groq, Novita, DeepInfra, NScale, Together, Sambanova, etc.)
estão servindo o modelo escolhido hoje, exibindo seus preços por milhão de tokens.
"""

import os
import sys
import requests
from dotenv import load_dotenv

# Carrega variáveis de ambiente do .env local ou do mini_lab
load_dotenv()
if not os.getenv("HF_TOKEN"):
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", "mini_lab", ".env"))

hf_token = os.getenv("HF_TOKEN")
if not hf_token:
    print("ERRO: HF_TOKEN não configurado no .env.")
    print("Adicione HF_TOKEN=seu_token no arquivo .env para consultar o catálogo.")
    sys.exit(1)

# Modelo padrão de referência para a aula
MODELO_ALVO = os.getenv("MODELO_ALVO", "meta-llama/Llama-3.1-8B-Instruct")

print(f"================================================================================")
print(f"Catálogo de Provedores em Tempo Real — Roteador Hugging Face")
print(f"Consultando provedores para o modelo: {MODELO_ALVO}")
print(f"================================================================================\n")

try:
    resposta = requests.get(
        "https://router.huggingface.co/v1/models",
        headers={"Authorization": f"Bearer {hf_token}"},
        timeout=30,
    )
    resposta.raise_for_status()
    dados = resposta.json().get("data", [])

    modelo_encontrado = None
    for m in dados:
        if m.get("id", "").lower() == MODELO_ALVO.lower():
            modelo_encontrado = m
            break

    if not modelo_encontrado:
        # Se não achou exato, busca por substring
        candidatos = [m for m in dados if MODELO_ALVO.lower() in m.get("id", "").lower()]
        if candidatos:
            modelo_encontrado = candidatos[0]
            print(f"[AVISO] Modelo exato não encontrado. Utilizando correspondência mais próxima: {modelo_encontrado['id']}")
        else:
            print(f"[ERRO] O modelo '{MODELO_ALVO}' não foi encontrado no roteador hoje.")
            print(f"Total de modelos disponíveis no catálogo: {len(dados)}")
            print("Modelos populares disponíveis:")
            for m in dados[:8]:
                print(f" - {m['id']}")
            sys.exit(1)

    provedores = modelo_encontrado.get("providers", [])
    print(f"Modelo: {modelo_encontrado['id']}")
    print(f"Total de provedores servindo este modelo hoje: {len(provedores)}\n")

    print(f"{'Provedor':<18} | {'Status':<8} | {'Janela Contexto':<16} | {'Preço Input (1M)':<18} | {'Preço Output (1M)':<18}")
    print("-" * 88)

    for p in provedores:
        nome_prov = p.get("provider", "desconhecido")
        status = p.get("status", "n/a")
        contexto = f"{p.get('context_length', 'n/a')} tokens"
        pricing = p.get("pricing") or {}
        preco_in = f"US$ {pricing.get('input', 'n/a'):.2f}" if isinstance(pricing.get("input"), (int, float)) else "Gratuito / N/D"
        preco_out = f"US$ {pricing.get('output', 'n/a'):.2f}" if isinstance(pricing.get("output"), (int, float)) else "Gratuito / N/D"
        
        print(f"{nome_prov:<18} | {status:<8} | {contexto:<16} | {preco_in:<18} | {preco_out:<18}")

    print("\n--------------------------------------------------------------------------------")
    print("DICA DE ROTEAMENTO NO SCRIPT:")
    print(f"Para direcionar para um provedor específico pelo roteador, use o sufixo no modelo:")
    for p in provedores[:3]:
        prov = p.get('provider')
        print(f" - Forçar {prov}: model='{modelo_encontrado['id']}:{prov}'")
    print(f" - Provedor mais barato: model='{modelo_encontrado['id']}:cheapest'")
    print(f" - Provedor mais rápido: model='{modelo_encontrado['id']}:fastest'")
    print("================================================================================")

except Exception as erro:
    print(f"Erro ao consultar o catálogo de modelos: {erro}")
    sys.exit(1)
