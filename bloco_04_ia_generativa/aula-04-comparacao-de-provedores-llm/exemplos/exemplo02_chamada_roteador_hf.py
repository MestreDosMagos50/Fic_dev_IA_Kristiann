"""
Exemplo 02 - Chamada via Roteador de Inferência Hugging Face

Demonstra o uso de um roteador agnóstico de inferência.
Um roteador recebe a chamada e despacha para provedores parceiros,
permitindo usar políticas dinâmicas como :fastest, :cheapest ou
forçar um backend específico (ex.: :novita, :deepinfra).
"""

import os
import sys
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
if not os.getenv("HF_TOKEN"):
    load_dotenv(os.path.join(os.path.dirname(__file__), "..", "mini_lab", ".env"))

hf_token = os.getenv("HF_TOKEN")

if not hf_token:
    print("ERRO: HF_TOKEN não encontrado no arquivo .env.")
    sys.exit(1)

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=hf_token,
)

modelo_com_politica = "meta-llama/Llama-3.1-8B-Instruct:cheapest"
pergunta = "Qual é o princípio fundamental da legalidade no direito administrativo brasileiro?"

print(f"Chamando roteador HF com modelo/política: {modelo_com_politica}...")
inicio = time.perf_counter()

try:
    resposta = client.chat.completions.create(
        model=modelo_com_politica,
        messages=[{"role": "user", "content": pergunta}],
        max_tokens=200,
    )
    tempo_total = time.perf_counter() - inicio
    print(f"Resposta recebida em {tempo_total:.3f}s:")
    print(resposta.choices[0].message.content)
    print(f"Usage: {resposta.usage}")
except Exception as erro:
    print(f"Falha na execução: {erro}")
