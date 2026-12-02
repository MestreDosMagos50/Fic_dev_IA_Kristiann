"""
Exemplo 01 — Transcrição Básica com Speech-to-Text (STT)
FIC DEV IA - Bloco 04: IA Generativa | Aula 05: Modelos de Áudio e Voz Sintética

Objetivo:
- Demonstrar a primeira chamada de transcrição de áudio com a API da OpenAI.
- Explicar a importância crucial do parâmetro `language="pt"` para evitar
  que silêncios ou ruídos iniciais induzam o modelo a transcrever em outro idioma.
- Apresentar o limite de 25 MB por requisição e formatos aceitos.
"""

from pathlib import Path
import os
import sys
from dotenv import load_dotenv
from openai import OpenAI

# Carrega variáveis de ambiente
load_dotenv()
diretorio_atual = Path(__file__).parent
load_dotenv(diretorio_atual.parent / "mini_lab" / ".env")

api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key and not api_key.startswith("sua_chave") else None


def transcrever(caminho_audio: Path, modelo: str = "gpt-transcribe", idioma: str = "pt") -> str:
    """
    Transcreve um arquivo de áudio de até 25 MB.
    
    Formatos aceitos pela API: mp3, mp4, mpeg, mpga, m4a, wav e webm.
    O parâmetro language="pt" orienta o decodificador acústico e o modelo
    de linguagem a priorizar o vocabulário e a gramática do português brasileiro.
    """
    if not caminho_audio.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {caminho_audio}")

    # Validação do limite de tamanho da API (25 MB)
    tamanho_mb = caminho_audio.stat().st_size / (1024 * 1024)
    if tamanho_mb > 25.0:
        raise ValueError(
            f"Arquivo de {tamanho_mb:.1f} MB excede o limite de 25 MB da API. "
            "Necessário comprimir taxa de amostragem ou fatiar com sobreposição."
        )

    if not client:
        # Modo didático / simulação quando a chave não está ativa
        return (
            "[SIMULAÇÃO DIDÁTICA - CHAVE NÃO CONFIGURADA]\n"
            "Bom dia a todos os membros do Conselho Estadual de Educação. "
            "Declaro aberta a nossa reunião ordinária. Na pauta de hoje, "
            "temos a deliberação do calendário escolar de 2026 e o plano de assistência estudantil."
        )

    try:
        with open(caminho_audio, "rb") as arquivo:
            resposta = client.audio.transcriptions.create(
                model=modelo,
                file=arquivo,
                language=idioma,
                response_format="text",
            )
            return str(resposta)
    except Exception as e:
        # Fallback para whisper-1 caso o modelo novo não esteja disponível na conta
        if "model" in str(e).lower() and modelo != "whisper-1":
            print(f"[Aviso] Modelo '{modelo}' indisponível no endpoint. Tentando fallback para 'whisper-1'...")
            with open(caminho_audio, "rb") as arquivo:
                resposta = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=arquivo,
                    language=idioma,
                    response_format="text",
                )
                return str(resposta)
        raise e


if __name__ == "__main__":
    print("=" * 70)
    print("Exemplo 01: Transcrição Básica com Speech-to-Text")
    print("=" * 70)

    audio_teste = diretorio_atual.parent / "mini_lab" / "audios" / "reuniao_conselho.mp3"
    
    if not audio_teste.exists():
        print(f"Arquivo de áudio não encontrado em: {audio_teste}")
        print("Dica: Execute antes o script 'mini_lab/src/preparar_audio_reuniao.py' para gerar o áudio de teste.")
        print("\nExibindo execução simulada de demonstração:")
        resultado = transcrever(Path(__file__), modelo="gpt-transcribe")
        print(resultado)
    else:
        print(f"Transcrevendo: {audio_teste.name} ({audio_teste.stat().st_size / 1024:.1f} KB)...")
        texto_transcrito = transcrever(audio_teste)
        print("\n--- Texto Transcrito ---")
        print(texto_transcrito)
