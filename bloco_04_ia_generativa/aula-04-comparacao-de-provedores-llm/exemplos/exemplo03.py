"""
Exemplo 03 - Padrão de Destino Definido por Variável Única de Configuração

Este script exemplifica o padrão arquitetural em que o provedor ou destino
de inferência é alterado alterando exclusivamente uma ÚNICA variável
(DESTINO), sem nenhuma modificação no fluxo ou corpo da aplicação.
"""

import os
import sys
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
if not os.getenv("HF_TOKEN") and not os.getenv("GROQ_API_KEY") and not os.getenv("OPENAI_API_KEY"):
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", "mini_lab", ".env"))

# ==============================================================================
# CONFIGURAÇÃO CENTRAL: Altere APENAS esta variável para mudar de destino!
# Opções disponíveis: "groq", "hf_cheapest", "hf_novita", "hf_deepinfra", "openai"
# ==============================================================================
DESTINO = "hf_cheapest"
# ==============================================================================

# Dicionário de destinos (mapeia base_url, variável de ambiente da chave e modelo)
DESTINOS_CONFIGURADOS = {
    "groq": {
        "nome": "Groq (Direto - LPU)",
        "base_url": "https://api.groq.com/openai/v1",
        "env_chave": "GROQ_API_KEY",
        "modelo": "llama-3.1-8b-instant",
        "preco_input_1m": 0.05,
        "preco_output_1m": 0.08,
    },
    "openai": {
        "nome": "OpenAI (Direto)",
        "base_url": "https://api.openai.com/v1",
        "env_chave": "OPENAI_API_KEY",
        "modelo": "gpt-4o-mini",
        "preco_input_1m": 0.15,
        "preco_output_1m": 0.60,
    },
    "hf_cheapest": {
        "nome": "Hugging Face Router (Política :cheapest)",
        "base_url": "https://router.huggingface.co/v1",
        "env_chave": "HF_TOKEN",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:cheapest",
        "preco_input_1m": 0.02,
        "preco_output_1m": 0.05,
    },
    "hf_novita": {
        "nome": "Hugging Face Router (Backend Novita)",
        "base_url": "https://router.huggingface.co/v1",
        "env_chave": "HF_TOKEN",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:novita",
        "preco_input_1m": 0.02,
        "preco_output_1m": 0.05,
    },
    "hf_deepinfra": {
        "nome": "Hugging Face Router (Backend DeepInfra)",
        "base_url": "https://router.huggingface.co/v1",
        "env_chave": "HF_TOKEN",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:deepinfra",
        "preco_input_1m": 0.02,
        "preco_output_1m": 0.05,
    },
}

if DESTINO not in DESTINOS_CONFIGURADOS:
    print(f"Erro: Destino '{DESTINO}' não reconhecido. Opções: {list(DESTINOS_CONFIGURADOS.keys())}")
    sys.exit(1)

config = DESTINOS_CONFIGURADOS[DESTINO]
chave = os.getenv(config["env_chave"])

print(f"================================================================================")
print(f"Executando com Destino Configurado: {config['nome']}")
print(f"Endpoint: {config['base_url']}")
print(f"Modelo:   {config['modelo']}")
print(f"================================================================================")

if not chave:
    print(f"Atenção: A variável de ambiente '{config['env_chave']}' não está preenchida no .env.")
    print("Para efetuar chamadas reais a este destino, configure a respectiva chave de API.")
    sys.exit(0)

# O restante do código NUNCA muda — ele consome o cliente instanciado dinamicamente:
client = OpenAI(
    base_url=config["base_url"],
    api_key=chave,
)

pergunta = "Qual é o prazo regulamentar para interposição de recurso administrativo na Lei 14.133/2021?"
inicio = time.perf_counter()

try:
    resposta = client.chat.completions.create(
        model=config["modelo"],
        messages=[{"role": "user", "content": pergunta}],
        max_tokens=250,
        temperature=0.3,
    )
    latencia = time.perf_counter() - inicio
    texto = resposta.choices[0].message.content
    usage = resposta.usage

    custo = (
        (usage.prompt_tokens * config["preco_input_1m"]) +
        (usage.completion_tokens * config["preco_output_1m"])
    ) / 1_000_000

    print(f"\n[Sucesso] Latência: {latencia:.3f}s")
    print(f"Tokens Prompt: {usage.prompt_tokens} | Tokens Saída: {usage.completion_tokens}")
    print(f"Custo estimado da chamada: US$ {custo:.6f}")
    print(f"\nResposta:\n{texto}")

except Exception as e:
    latencia = time.perf_counter() - inicio
    print(f"\n[Falha tratada] ({latencia:.2f}s): {e}")
