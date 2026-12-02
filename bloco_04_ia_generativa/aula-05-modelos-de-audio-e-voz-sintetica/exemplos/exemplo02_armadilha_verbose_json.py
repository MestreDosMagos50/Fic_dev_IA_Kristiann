"""
Exemplo 02 — A Armadilha do verbose_json
FIC DEV IA - Bloco 04: IA Generativa | Aula 05: Modelos de Áudio e Voz Sintética

Objetivo:
- Demonstrar a mudança de compatibilidade na API de transcrição da OpenAI:
  modelos mais modernos (gpt-transcribe, gpt-4o-mini-transcribe) NÃO aceitam
  `response_format="verbose_json"`, devolvendo erro HTTP 400.
- Evidenciar que marcas de tempo e timestamps detalhados continuam sendo
  recurso exclusivo do `whisper-1`.
"""

from pathlib import Path
import os
from dotenv import load_dotenv
from openai import OpenAI, BadRequestError

load_dotenv()
diretorio_atual = Path(__file__).parent
load_dotenv(diretorio_atual.parent / "mini_lab" / ".env")

api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key and not api_key.startswith("sua_chave") else None

TABELA_COMPATIBILIDADE = """
+----------------------------+-----------+----------------+--------------------------+
| Formato de Resposta        | whisper-1 | gpt-transcribe | gpt-4o-transcribe-diarize|
+----------------------------+-----------+----------------+--------------------------+
| text e json                |    Sim    |      Sim       |           Sim            |
| verbose_json               |    Sim    |      NÃO       |           NÃO            |
| srt e vtt (legendas)       |    Sim    |      NÃO       |           NÃO            |
| diarized_json (falantes)   |    NÃO    |      NÃO       |           Sim            |
| timestamp_granularities    |    Sim    |      NÃO       |           NÃO            |
+----------------------------+-----------+----------------+--------------------------+
"""


def testar_formato_no_modelo(caminho_audio: Path, modelo: str, formato: str):
    """Tenta requisitar uma transcrição com um formato específico e captura o erro 400."""
    print(f"\nTestando: Modelo='{modelo}' com response_format='{formato}'...")
    
    if not client:
        if formato == "verbose_json" and modelo != "whisper-1":
            print(f"❌ [ERRO 400 ESPERADO]: response_format '{formato}' is not compatible with model '{modelo}'.")
            print("   -> Causa: Modelos pós-2024 foram otimizados para texto rápido e rejeitam metadados temporais.")
        else:
            print(f"✅ [SUCESSO ESPERADO]: O modelo '{modelo}' aceita o formato '{formato}'.")
        return

    try:
        with open(caminho_audio, "rb") as arq:
            resp = client.audio.transcriptions.create(
                model=modelo,
                file=arq,
                response_format=formato,
                language="pt",
            )
            print(f"✅ Sucesso com {modelo} ({formato})! Retorno recebido.")
    except BadRequestError as e:
        print(f"❌ Erro HTTP 400 capturado com sucesso:")
        print(f"   Mensagem da API: {e.message}")
    except Exception as e:
        print(f"ℹ️ Outra exceção: {e}")


if __name__ == "__main__":
    print("=" * 75)
    print("Exemplo 02: A Armadilha do verbose_json e a Matriz de Compatibilidade")
    print("=" * 75)
    print(TABELA_COMPATIBILIDADE)

    audio_teste = diretorio_atual.parent / "mini_lab" / "audios" / "reuniao_conselho.mp3"
    caminho = audio_teste if audio_teste.exists() else Path(__file__)

    # 1. whisper-1 aceita verbose_json normalmente
    testar_formato_no_modelo(caminho, "whisper-1", "verbose_json")

    # 2. gpt-transcribe rejeita verbose_json (Armadilha em códigos legados!)
    testar_formato_no_modelo(caminho, "gpt-transcribe", "verbose_json")

    # 3. gpt-transcribe aceita o formato text padrão
    testar_formato_no_modelo(caminho, "gpt-transcribe", "text")
    
    print("\n" + "=" * 75)
    print("Conclusão Prática:")
    print("Não existe um modelo melhor em tudo. Escolha pelo formato necessário:")
    print("- Se precisa de texto rápido e barato: gpt-transcribe")
    print("- Se precisa de legendas temporizadas (srt, vtt, verbose_json): whisper-1")
    print("- Se precisa de separação de quem falou: gpt-4o-transcribe-diarize")
    print("=" * 75)
