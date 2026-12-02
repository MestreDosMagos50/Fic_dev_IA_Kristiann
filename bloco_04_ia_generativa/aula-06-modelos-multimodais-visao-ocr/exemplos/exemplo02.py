# ============================================================
# Aula 06 – Modelos Multimodais: Visão e OCR
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 02: Imagem local em base64 e o efeito do parâmetro detail
# Seção 3 – Enviando Imagens para a API
# Requisitos: pip install openai python-dotenv
# ============================================================

import base64
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
cliente = OpenAI()

MODELO = "gpt-5.6-luna"

TIPOS_MIME = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".gif": "image/gif",
    ".webp": "image/webp",
}


def imagem_como_data_url(caminho: str) -> str:
    """Lê uma imagem local e devolve a data URL em base64 aceita pela API."""
    extensao = Path(caminho).suffix.lower()
    tipo_mime = TIPOS_MIME.get(extensao)
    if tipo_mime is None:
        raise ValueError(f"Formato não suportado: {extensao}")

    dados = Path(caminho).read_bytes()
    codificada = base64.standard_b64encode(dados).decode("utf-8")
    return f"data:{tipo_mime};base64,{codificada}"


def analisar_imagem_local(caminho: str, pergunta: str, detail: str = "auto") -> dict:
    """Envia uma imagem local ao modelo e devolve resposta e consumo de tokens.

    Args:
        caminho: caminho do arquivo de imagem.
        pergunta: instrução sobre a imagem.
        detail: "high", "low" ou "auto" — controla a resolução com que o modelo
            enxerga a imagem e, portanto, o número de tokens de entrada.
    """
    inicio = time.time()
    resposta = cliente.responses.create(
        model=MODELO,
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": pergunta},
                    {
                        "type": "input_image",
                        "image_url": imagem_como_data_url(caminho),
                        "detail": detail,
                    },
                ],
            }
        ],
        max_output_tokens=1500,
    )
    return {
        "texto": resposta.output_text.strip(),
        "tokens_entrada": resposta.usage.input_tokens,
        "tokens_saida": resposta.usage.output_tokens,
        "segundos": round(time.time() - inicio, 1),
    }


if __name__ == "__main__":
    ARQUIVO = "documento_teste.png"
    PERGUNTA = (
        "Responda apenas com os dois valores, separados por ponto e vírgula: "
        "o número do ofício e a matrícula da signatária."
    )

    print("Valor correto no documento: 147/2024/SEMA-MT ; 118.472-3\n")
    for nivel in ("low", "high"):
        r = analisar_imagem_local(ARQUIVO, PERGUNTA, detail=nivel)
        print(
            f"detail={nivel:<4}  entrada={r['tokens_entrada']:>5} tokens  "
            f"saída={r['tokens_saida']:>4}  {r['segundos']:>4}s  ->  {r['texto']!r}"
        )

    # Transcrição integral da página, já com a instrução de não inventar texto.
    print("\n--- transcrição completa (detail=high) ---")
    transcricao = analisar_imagem_local(
        ARQUIVO,
        "Transcreva integralmente o texto deste documento, preservando a ordem de leitura. "
        "Reproduza o quadro de itens como tabela em Markdown. "
        "Escreva [ilegível] onde não for possível ler com segurança e não complete "
        "nenhuma informação que não esteja visível.",
        detail="high",
    )
    print(transcricao["texto"])
