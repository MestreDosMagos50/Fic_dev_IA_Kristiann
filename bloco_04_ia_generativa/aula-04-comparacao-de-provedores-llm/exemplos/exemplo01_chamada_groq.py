"""
Exemplo 01 - Chamada Direta ao Provedor Groq

Demonstra como utilizar o SDK padrão da OpenAI apontando diretamente
para a infraestrutura especializada de LPUs da Groq (https://api.groq.com/openai/v1),
conhecida por altíssima velocidade e baixa latência de inferência.
"""

import os
import sys
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
if not os.getenv("GROQ_API_KEY"):
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", "mini_lab", ".env"))

groq_key = os.getenv("GROQ_API_KEY")

if not groq_key:
    print("AVISO: GROQ_API_KEY não encontrada no arquivo .env.")
    print("Para executar chamadas na Groq, obtenha uma chave gratuita em https://console.groq.com/keys")
    sys.exit(0)

# O SDK da OpenAI se conecta a qualquer provedor compatível mudando apenas base_url e api_key
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=groq_key,
)

pergunta = "Explique em uma frase o que é uma licitação pública."
modelo = "llama-3.1-8b-instant"

print(f"Enviando pergunta para Groq ({modelo})...")
inicio = time.perf_counter()

try:
    resposta = client.chat.completions.create(
        model=modelo,
        messages=[{"role": "user", "content": pergunta}],
        temperature=0.2,
        max_tokens=150,
    )
    tempo_total = time.perf_counter() - inicio
    conteudo = resposta.choices[0].message.content
    usage = resposta.usage

    print(f"\nResposta recebida em {tempo_total:.3f}s:")
    print(conteudo)
    print(f"\nTokens prompt: {usage.prompt_tokens} | Tokens saída: {usage.completion_tokens}")

except Exception as erro:
    print(f"Erro na chamada: {erro}")
