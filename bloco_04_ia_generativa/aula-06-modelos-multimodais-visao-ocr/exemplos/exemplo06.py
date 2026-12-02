# ============================================================
# Aula 06 – Modelos Multimodais: Visão e OCR
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 06: A mesma tarefa no Google Gemini (EXEMPLO ILUSTRATIVO)
# Seção 3 – Enviando Imagens para a API
# Requisitos: pip install google-genai python-dotenv
# ------------------------------------------------------------
# ATENÇÃO: este exemplo NÃO foi executado na preparação do material,
# porque o ambiente do curso não dispõe de GOOGLE_API_KEY. Ele está
# aqui para evidenciar que a mesma tarefa se resolve em provedores
# distintos, com diferenças pequenas de sintaxe. Com uma chave própria,
# obtida em https://aistudio.google.com/apikey, o código funciona.
# ============================================================

import base64
import os
from pathlib import Path

from dotenv import load_dotenv
from google import genai

load_dotenv()

# A partir de dezembro de 2025 a interface recomendada do Gemini é a
# Interactions API. O método client.models.generate_content() continua
# funcionando, mas a documentação oficial passou a marcá-lo como legado.
cliente = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

MODELO = "gemini-3.7-flash"  # modelo usado pela própria documentação oficial

INSTRUCAO = (
    "Transcreva integralmente o texto deste documento escaneado, preservando a ordem "
    "de leitura e a grafia original. Escreva [ilegível] onde não for possível ler."
)


def transcrever_inline(caminho: str, modelo: str = MODELO) -> str:
    """Envia a imagem embutida na requisição, em base64 (arquivos pequenos)."""
    bytes_imagem = Path(caminho).read_bytes()

    interacao = cliente.interactions.create(
        model=modelo,
        input=[
            {"type": "text", "text": INSTRUCAO},
            {
                "type": "image",
                "data": base64.b64encode(bytes_imagem).decode("utf-8"),
                "mime_type": "image/png",
            },
        ],
    )
    return interacao.output_text


def transcrever_por_upload(caminho: str, modelo: str = MODELO) -> str:
    """Envia o arquivo pela Files API, caminho indicado para arquivos grandes.

    O limite para dados embutidos na requisição é de 20 MB, somados prompt,
    instruções e bytes do arquivo. Acima disso, o upload é obrigatório.
    Os arquivos enviados permanecem 48 horas disponíveis na Files API.
    """
    arquivo = cliente.files.upload(file=caminho)

    interacao = cliente.interactions.create(
        model=modelo,
        input=[
            {"type": "text", "text": INSTRUCAO},
            {"type": "image", "uri": arquivo.uri, "mime_type": arquivo.mime_type},
        ],
    )
    return interacao.output_text


def transcrever_pdf(caminho_pdf: str, modelo: str = MODELO) -> str:
    """Envia um PDF inteiro, tratado nativamente pelo modelo.

    Cada página do PDF é convertida em 258 tokens. O limite é de 50 MB
    ou 1.000 páginas por arquivo.
    """
    arquivo = cliente.files.upload(file=caminho_pdf)

    interacao = cliente.interactions.create(
        model=modelo,
        input=[
            {"type": "document", "uri": arquivo.uri, "mime_type": arquivo.mime_type},
            {"type": "text", "text": INSTRUCAO},
        ],
    )
    return interacao.output_text


if __name__ == "__main__":
    print(transcrever_inline("documento_degradado.png"))
    print("\n--- via Files API ---")
    print(transcrever_por_upload("documento_degradado.png"))
    print("\n--- PDF completo ---")
    print(transcrever_pdf("documento_teste.pdf"))
