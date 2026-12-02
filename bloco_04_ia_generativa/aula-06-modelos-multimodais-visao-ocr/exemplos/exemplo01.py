# ============================================================
# Aula 06 – Modelos Multimodais: Visão e OCR
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 01: Analisar imagem a partir de uma URL pública
# Seção 3 – Enviando Imagens para a API
# Requisitos: pip install openai python-dotenv
# ============================================================

import os

from dotenv import load_dotenv
from openai import OpenAI

# Carrega OPENAI_API_KEY do arquivo .env da pasta do projeto.
load_dotenv()
cliente = OpenAI()

MODELO = "gpt-5.6-luna"  # rápido e econômico; troque por gpt-5.6-terra se precisar de mais precisão


def analisar_imagem_url(url_imagem: str, pergunta: str, modelo: str = MODELO) -> str:
    """Analisa uma imagem pública a partir de sua URL.

    Args:
        url_imagem: endereço público da imagem (a API baixa o arquivo).
        pergunta: instrução sobre o que observar na imagem.
        modelo: identificador do modelo multimodal.

    Returns:
        O texto produzido pelo modelo.
    """
    resposta = cliente.responses.create(
        model=modelo,
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": pergunta},
                    {"type": "input_image", "image_url": url_imagem},
                ],
            }
        ],
        max_output_tokens=1500,
    )
    return resposta.output_text


if __name__ == "__main__":
    # Fotografia pública de formulários sobre uma mesa.
    URL = "https://images.unsplash.com/photo-1554224155-6726b3ff858f?w=640"

    texto = analisar_imagem_url(
        URL,
        "Descreva esta imagem. Indique quantos documentos aparecem, "
        "que tipo de documento parecem ser e quais objetos estão sobre a mesa. "
        "Se algum texto for legível, transcreva-o.",
    )
    print(texto)

    # A mesma função serve para perguntas objetivas sobre a imagem.
    print("\n--- pergunta objetiva ---")
    print(analisar_imagem_url(URL, "Há algum aparelho eletrônico na imagem? Responda em uma frase."))
