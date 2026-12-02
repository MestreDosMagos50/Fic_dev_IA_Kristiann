# ============================================================
# Aula 06 – Modelos Multimodais: Visão e OCR
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 04: OCR com modelos de pesos abertos (Groq e Hugging Face)
# Seção 5 – Pesos Abertos e Soberania de Dados
# Requisitos: pip install openai python-dotenv
# ============================================================

import base64
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# Groq e o roteador do Hugging Face expõem a mesma interface da OpenAI.
# Muda apenas o base_url, a chave e o nome do modelo.
PROVEDORES = {
    "Groq": {
        "cliente": OpenAI(
            base_url="https://api.groq.com/openai/v1",
            api_key=os.getenv("GROQ_API_KEY"),
        ),
        "modelo": "qwen/qwen3.8-27b",
    },
    "Hugging Face": {
        "cliente": OpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=os.getenv("HF_TOKEN"),
        ),
        "modelo": "Qwen/Qwen3-VL-30B-A3B-Instruct",
    },
}

INSTRUCAO = (
    "Transcreva integralmente o texto deste documento escaneado, preservando a ordem "
    "de leitura e a grafia original, inclusive a ausência de acentos onde ela ocorrer. "
    "Não corrija e não complete nada. Escreva [ilegível] onde não for possível ler."
)


def data_url(caminho: str) -> str:
    dados = base64.standard_b64encode(Path(caminho).read_bytes()).decode("utf-8")
    return f"data:image/png;base64,{dados}"


def transcrever(cliente: OpenAI, modelo: str, caminho: str) -> dict:
    """Envia a imagem a um modelo de pesos abertos no formato Chat Completions."""
    inicio = time.time()
    resposta = cliente.chat.completions.create(
        model=modelo,
        messages=[
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": INSTRUCAO},
                    {"type": "image_url", "image_url": {"url": data_url(caminho)}},
                ],
            }
        ],
        max_tokens=3000,
    )
    return {
        "texto": (resposta.choices[0].message.content or "").strip(),
        "segundos": round(time.time() - inicio, 1),
        "tokens_entrada": resposta.usage.prompt_tokens,
        "tokens_saida": resposta.usage.completion_tokens,
    }


if __name__ == "__main__":
    ARQUIVO = "documento_degradado.png"

    for nome, cfg in PROVEDORES.items():
        try:
            r = transcrever(cfg["cliente"], cfg["modelo"], ARQUIVO)
        except Exception as erro:  # catálogos mudam; nunca deixe o lote parar
            print(f"\n### {nome} ({cfg['modelo']}) — falhou: {type(erro).__name__}: {erro}")
            continue

        print(f"\n### {nome} — {cfg['modelo']}")
        print(
            f"{r['segundos']}s | entrada {r['tokens_entrada']} tokens | "
            f"saída {r['tokens_saida']} tokens | {len(r['texto'])} caracteres"
        )
        print(r["texto"])
