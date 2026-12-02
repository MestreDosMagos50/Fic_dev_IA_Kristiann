# ============================================================
# Aula 13 – Construindo um Assistente de Documentos
# Exemplo 04: Trocando o Provedor sem Reconstruir o Assistente
# ============================================================
"""Demonstra a independência do acervo vetorial em relação ao provedor de LLM.

A camada de indexação, chunking, metadados e limiar permanece intocada.
Apenas o cliente de geração e o identificador do modelo são substituídos.
"""

import os
import pathlib
from dotenv import load_dotenv
from openai import OpenAI

try:
    from assistente import AssistenteDocumentos
except ImportError:
    from exemplo02 import AssistenteDocumentos

PASTA = pathlib.Path(__file__).parent
load_dotenv(PASTA / ".env")
load_dotenv(PASTA.parent / "mini_lab" / ".env")

PDF_TESTE = PASTA / "edital_exemplo.pdf"


def testar_openai():
    print("=== Teste com OpenAI (gpt-5.6-luna) ===")
    assistente = AssistenteDocumentos(modelo="gpt-5.6-luna")
    if PDF_TESTE.exists():
        assistente.carregar_documento(str(PDF_TESTE))
        res = assistente.perguntar("Qual o prazo para envio das propostas?")
        print(f"Resposta: {res['resposta']}")
        print(f"Fundamentada: {res['fundamentada']}")


def testar_groq():
    print("\n=== Teste com Groq (compatível OpenAI SDK) ===")
    groq_key = os.getenv("GROQ_API_KEY")
    if not groq_key:
        print("Aviso: GROQ_API_KEY não encontrada no .env. Pule este teste se não possuir chave Groq.")
        return

    cliente_groq = OpenAI(
        base_url="https://api.groq.com/openai/v1",
        api_key=groq_key,
    )

    assistente_groq = AssistenteDocumentos(
        modelo="openai/gpt-oss-120b",
        cliente=cliente_groq,
        parametros_geracao={"max_completion_tokens": 2000, "reasoning_effort": "low"},
    )
    if PDF_TESTE.exists():
        assistente_groq.carregar_documento(str(PDF_TESTE))
        res = assistente_groq.perguntar("Qual o prazo para envio das propostas?")
        print(f"Resposta: {res['resposta']}")
        print(f"Fundamentada: {res['fundamentada']}")


if __name__ == "__main__":
    testar_openai()
    testar_groq()
