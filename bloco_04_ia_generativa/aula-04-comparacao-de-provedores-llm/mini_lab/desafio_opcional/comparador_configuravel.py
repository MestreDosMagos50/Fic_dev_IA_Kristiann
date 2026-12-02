"""
Mini LAB - Desafio Opcional (Parte 4)
Script Reescrito com Destino Definido por Variável Única de Configuração

Seguindo o padrão do exemplo03.py, este script permite alternar
completamente entre provedores diretos (Groq, OpenAI) e roteadores (Hugging Face)
alterando EXCLUSIVAMENTE a variável `DESTINO_ATIVO`, sem nenhuma alteração
no fluxo ou no corpo do código.
"""

import os
import sys
import time
import argparse
from dotenv import load_dotenv
from openai import OpenAI

# Adiciona o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from tabela_precos import calcular_custo_chamada

load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

# ==============================================================================
# CONFIGURAÇÃO CENTRAL — ALTERE APENAS ESTA VARIÁVEL PARA TROCAR DE DESTINO!
# Opções: "groq", "openai", "hf_cheapest", "hf_fastest", "hf_novita", "hf_deepinfra"
# ==============================================================================
DESTINO_ATIVO = "groq"
# ==============================================================================

MAPA_DESTINOS = {
    "groq": {
        "nome": "Groq Direct (LPU Engine)",
        "base_url": "https://api.groq.com/openai/v1",
        "env_chave": "GROQ_API_KEY",
        "modelo": "llama-3.1-8b-instant",
        "chave_tabela": "groq_llama3_8b",
        "categoria": "Contratação Direta",
    },
    "openai": {
        "nome": "OpenAI Direct (GPT-4o Mini)",
        "base_url": "https://api.openai.com/v1",
        "env_chave": "OPENAI_API_KEY",
        "modelo": "gpt-4o-mini",
        "chave_tabela": "openai_gpt4o_mini",
        "categoria": "Contratação Direta",
    },
    "hf_cheapest": {
        "nome": "Hugging Face Router (:cheapest)",
        "base_url": "https://router.huggingface.co/v1",
        "env_chave": "HF_TOKEN",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:cheapest",
        "chave_tabela": "hf_cheapest",
        "categoria": "Roteador Agregador",
    },
    "hf_fastest": {
        "nome": "Hugging Face Router (:fastest)",
        "base_url": "https://router.huggingface.co/v1",
        "env_chave": "HF_TOKEN",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:fastest",
        "chave_tabela": "hf_fastest",
        "categoria": "Roteador Agregador",
    },
    "hf_novita": {
        "nome": "Hugging Face Router (Backend Novita)",
        "base_url": "https://router.huggingface.co/v1",
        "env_chave": "HF_TOKEN",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:novita",
        "chave_tabela": "hf_novita",
        "categoria": "Roteador Agregador",
    },
    "hf_deepinfra": {
        "nome": "Hugging Face Router (Backend DeepInfra)",
        "base_url": "https://router.huggingface.co/v1",
        "env_chave": "HF_TOKEN",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:deepinfra",
        "chave_tabela": "hf_deepinfra",
        "categoria": "Roteador Agregador",
    },
}

PERGUNTAS = [
    "O que é a Lei 14.133/2021 e qual norma ela substituiu?",
    "Redija um e-mail formal solicitando informações sobre o andamento de um processo administrativo.",
    "Um contrato de R$ 100.000,00 recebe reajuste de 5%. Qual é o novo valor?",
]


def executar_bateria():
    # Permite sobrescrever via linha de comando opcionalmente (ex: --destino openai)
    parser = argparse.ArgumentParser(description="Comparador Configurável de Destino Único")
    parser.add_argument("--destino", default=DESTINO_ATIVO, choices=list(MAPA_DESTINOS.keys()))
    args, _ = parser.parse_known_args()
    destino_selecionado = args.destino

    config = MAPA_DESTINOS[destino_selecionado]
    chave = os.getenv(config["env_chave"])

    print("=" * 80)
    print(f"DESAFIO OPCIONAL — EXECUÇÃO MONO-CONFIGURAÇÃO")
    print(f"Destino Selecionado: {config['nome']} ({config['categoria']})")
    print(f"Endpoint:            {config['base_url']}")
    print(f"Modelo Ativo:        {config['modelo']}")
    print("=" * 80)

    if not chave:
        print(f"\n[ATENÇÃO] A variável {config['env_chave']} não está configurada no .env.")
        print(f"Configure a chave no .env para realizar chamadas reais a este destino.\n")
        return

    # Inicialização uniforme e agnóstica do cliente
    client = OpenAI(
        base_url=config["base_url"],
        api_key=chave,
        timeout=35.0,
    )

    # O corpo de execução do loop permanece 100% idêntico e desacoplado:
    for idx, pergunta in enumerate(PERGUNTAS, start=1):
        print(f"\n--- [Pergunta {idx}/3] ---")
        print(f"Prompt: {pergunta}")
        inicio = time.perf_counter()

        try:
            resposta = client.chat.completions.create(
                model=config["modelo"],
                messages=[{"role": "user", "content": pergunta}],
                temperature=0.2,
                max_tokens=350,
            )
            latencia = time.perf_counter() - inicio
            conteudo = resposta.choices[0].message.content or ""
            usage = resposta.usage
            tokens_in = getattr(usage, "prompt_tokens", 0) if usage else 0
            tokens_out = getattr(usage, "completion_tokens", 0) if usage else 0
            custo = calcular_custo_chamada(config["chave_tabela"], tokens_in, tokens_out)

            print(f"[Sucesso] Tempo: {latencia:.2f}s | In: {tokens_in} tok | Out: {tokens_out} tok | Custo: US$ {custo:.6f}")
            print(f"Resposta:\n{conteudo.strip()}\n")

        except Exception as e:
            latencia = time.perf_counter() - inicio
            print(f"[Falha Tratada] ({latencia:.2f}s) Erro: {e}\n")


if __name__ == "__main__":
    executar_bateria()
