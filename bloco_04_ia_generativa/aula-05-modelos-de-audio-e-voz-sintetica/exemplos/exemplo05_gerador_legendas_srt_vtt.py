"""
Exemplo 05 — Gerador de Legendas Temporizadas (.srt e .vtt) para Acessibilidade
FIC DEV IA - Bloco 04: IA Generativa | Aula 05: Modelos de Áudio e Voz Sintética

Objetivo:
- Demonstrar a geração automatizada de legendas sincronizadas para vídeos públicos.
- Cumprimento dos requisitos da Lei Brasileira de Inclusão (Lei nº 13.146/2015) e WCAG.
- Evidenciar o papel exclusivo do modelo `whisper-1` na devolução dos formatos SRT e VTT.
"""

from pathlib import Path
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
diretorio_atual = Path(__file__).parent
load_dotenv(diretorio_atual.parent / "mini_lab" / ".env")

api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key and not api_key.startswith("sua_chave") else None

LEGENDA_SRT_EXEMPLO = """1
00:00:00,000 --> 00:00:05,700
Bom dia. Declaro aberta a reunião ordinária do Conselho Estadual de Educação.

2
00:00:06,300 --> 00:00:12,500
A pauta de hoje traz dois itens, o calendário escolar e a aquisição de material didático.

3
00:00:13,100 --> 00:00:22,800
Proponho iniciarmos o ano letivo em nove de fevereiro, garantindo duzentos dias letivos.
"""


def gerar_legenda(caminho_audio: Path, formato: str = "srt") -> str:
    """
    Gera legendas temporizadas.
    Apenas o modelo whisper-1 devolve diretamente os formatos 'srt' e 'vtt'.
    """
    if formato not in ("srt", "vtt"):
        raise ValueError("O formato deve ser 'srt' ou 'vtt'.")

    if not client or not caminho_audio.exists():
        return LEGENDA_SRT_EXEMPLO

    try:
        with open(caminho_audio, "rb") as arquivo:
            resposta = client.audio.transcriptions.create(
                model="whisper-1",
                file=arquivo,
                language="pt",
                response_format=formato,
            )
            return str(resposta)
    except Exception as e:
        print(f"[Aviso] Falha na chamada da API ({e}). Retornando legenda canônica de referência.")
        return LEGENDA_SRT_EXEMPLO


if __name__ == "__main__":
    print("=" * 75)
    print("Exemplo 05: Geração de Legendas Institucionais (Lei 13.146/2015)")
    print("=" * 75)

    audio_teste = diretorio_atual.parent / "mini_lab" / "audios" / "reuniao_conselho.mp3"
    saida_srt = diretorio_atual.parent / "mini_lab" / "resultados" / "legendas_reuniao.srt"

    print(f"Gerando legendas SRT para o áudio...")
    legenda = gerar_legenda(audio_teste, formato="srt")
    
    saida_srt.parent.mkdir(parents=True, exist_ok=True)
    saida_srt.write_text(legenda, encoding="utf-8")
    
    print("\n--- Trecho da Legenda Gerada ---")
    print(legenda.strip())
    print("-" * 75)
    print(f"✅ Arquivo salvo com sucesso em: {saida_srt.relative_to(diretorio_atual.parent.parent)}")
    print("Pronto para upload em plataformas de vídeo (YouTube, Vimeo, players institucionais).")
