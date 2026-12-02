# ============================================================
# Aula 06 – Modelos Multimodais: Visão e OCR
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 03: OCR clássico (Tesseract) x modelo multimodal
# Seção 4 – As Três Rotas do OCR em 2026
# Requisitos: pip install openai pytesseract pillow python-dotenv
#   Além do pacote Python, é preciso instalar o binário do Tesseract
#   e o pacote de idioma português:
#     macOS:  brew install tesseract tesseract-lang
#     Ubuntu: sudo apt install tesseract-ocr tesseract-ocr-por
# ============================================================

import base64
import time
from pathlib import Path

import pytesseract
from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image

load_dotenv()
cliente = OpenAI()

MODELO = "gpt-5.6-luna"

INSTRUCAO = (
    "Transcreva integralmente o texto deste documento escaneado, preservando a ordem "
    "de leitura e a grafia original, inclusive a ausência de acentos onde ela ocorrer. "
    "Não corrija, não complete e não modernize nada. "
    "Escreva [ilegível] em cada trecho que não puder ser lido com segurança."
)


def ocr_tesseract(caminho: str, idioma: str = "por") -> dict:
    """Executa OCR clássico, inteiramente na máquina local."""
    inicio = time.time()
    texto = pytesseract.image_to_string(Image.open(caminho), lang=idioma)
    return {"texto": texto.strip(), "segundos": round(time.time() - inicio, 1)}


def ocr_multimodal(caminho: str, modelo: str = MODELO) -> dict:
    """Executa OCR enviando a página inteira a um modelo multimodal."""
    dados = base64.standard_b64encode(Path(caminho).read_bytes()).decode("utf-8")
    inicio = time.time()
    resposta = cliente.responses.create(
        model=modelo,
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": INSTRUCAO},
                    {
                        "type": "input_image",
                        "image_url": f"data:image/png;base64,{dados}",
                        "detail": "high",
                    },
                ],
            }
        ],
        max_output_tokens=4000,
    )
    return {
        "texto": resposta.output_text.strip(),
        "segundos": round(time.time() - inicio, 1),
        "tokens_entrada": resposta.usage.input_tokens,
        "tokens_saida": resposta.usage.output_tokens,
    }


def resumo(texto: str, linhas: int = 8) -> str:
    """Devolve as primeiras linhas não vazias, para exibição comparativa."""
    uteis = [l for l in texto.splitlines() if l.strip()]
    corte = "\n".join(uteis[:linhas])
    return corte if len(uteis) <= linhas else corte + f"\n... (+{len(uteis) - linhas} linhas)"


if __name__ == "__main__":
    for arquivo in ("documento_teste.png", "documento_degradado.png"):
        print("=" * 68)
        print(arquivo)
        print("=" * 68)

        t = ocr_tesseract(arquivo)
        print(f"\n[Tesseract] {t['segundos']}s, {len(t['texto'])} caracteres")
        print(resumo(t["texto"]))

        m = ocr_multimodal(arquivo)
        print(
            f"\n[{MODELO}] {m['segundos']}s, {len(m['texto'])} caracteres, "
            f"{m['tokens_entrada']} tokens de entrada, {m['tokens_saida']} de saída"
        )
        print(resumo(m["texto"]))
        print()
