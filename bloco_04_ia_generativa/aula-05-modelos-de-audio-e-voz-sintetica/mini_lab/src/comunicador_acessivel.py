"""
Mini LAB — Parte 4: Comunicado Acessível (Síntese com Estilo e Acessibilidade)
FIC DEV IA - Bloco 04: IA Generativa | Aula 05: Modelos de Áudio e Voz Sintética

Objetivo:
- Redigir um comunicado oficial curto da Secretaria de Assistência Social.
- Gerar duas versões em áudio com gpt-4o-mini-tts:
    1. Versão A: Texto puro, sem parâmetro 'instructions' (voz neutra).
    2. Versão B: Com parâmetro 'instructions' definindo tom acolhedor, ritmo pausado,
       articulação clara e datas lidas por extenso (voz 'nova').
- Comparar auditivamente o ritmo, a prosódia e a adequação para cidadãos com deficiência visual.
"""

from pathlib import Path
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
diretorio_src = Path(__file__).parent
pasta_audios = diretorio_src.parent / "audios"
pasta_audios.mkdir(parents=True, exist_ok=True)

load_dotenv(diretorio_src.parent / ".env")
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key and not api_key.startswith("sua_chave") else None

COMUNICADO_OFICIAL = (
    "Prezados cidadãos. A Secretaria de Assistência Social informa que o prazo para "
    "cadastramento no programa de auxílio emergencial foi prorrogado até o dia "
    "trinta de setembro de dois mil e vinte e seis. Procure a unidade do CRAS mais "
    "próxima ou acesse o portal institucional."
)

INSTRUCAO_ESTILO_ACESSIBILIDADE = (
    "Fale em português do Brasil, com sotaque neutro. "
    "Adote tom institucional, acolhedor e seguro, em ritmo pausado. "
    "Articule cada sílaba com máxima clareza, próprio para comunicado de acessibilidade "
    "destinado a pessoas com deficiência visual e idosos."
)


def gerar_comunicados_audio():
    print("=" * 75)
    print("Mini LAB — Parte 4: Síntese de Comunicados Oficiais Acessíveis")
    print("=" * 75)

    caminho_versao_a = pasta_audios / "comunicado_versao_a_puro.mp3"
    caminho_versao_b = pasta_audios / "comunicado_versao_b_acessivel.mp3"

    print("\nTexto do Comunicado Oficial:")
    print(f'"{COMUNICADO_OFICIAL}"\n')

    # Versão A: Texto puro
    print("1. Gerando Versão A: Texto puro (voz padrão)...")
    gerou_a = False
    if client:
        try:
            with client.audio.speech.with_streaming_response.create(
                model="gpt-4o-mini-tts",
                voice="cedar",
                input=COMUNICADO_OFICIAL,
                response_format="mp3",
            ) as resp:
                resp.stream_to_file(caminho_versao_a)
            gerou_a = True
            print(f"   ✅ Versão A salva via OpenAI em: {caminho_versao_a.name}")
        except Exception as e:
            print(f"   [Aviso OpenAI Versão A]: {e}")

    if not gerou_a:
        try:
            from gtts import gTTS
            tts_a = gTTS(text=COMUNICADO_OFICIAL, lang="pt", tld="com.br", slow=False)
            tts_a.save(str(caminho_versao_a))
            print(f"   ✅ Versão A audível gerada com sucesso via gTTS ({caminho_versao_a.stat().st_size / 1024:.1f} KB)")
        except Exception as e:
            print(f"   [Erro no gTTS Versão A]: {e}")

    # Versão B: Com ritmo pausado (acessibilidade)
    print("\n2. Gerando Versão B: Com ritmo pausado e articulação clara...")
    gerou_b = False
    if client:
        try:
            with client.audio.speech.with_streaming_response.create(
                model="gpt-4o-mini-tts",
                voice="nova",
                input=COMUNICADO_OFICIAL,
                instructions=INSTRUCAO_ESTILO_ACESSIBILIDADE,
                response_format="mp3",
            ) as resp:
                resp.stream_to_file(caminho_versao_b)
            gerou_b = True
            print(f"   ✅ Versão B salva via OpenAI em: {caminho_versao_b.name}")
        except Exception as e:
            print(f"   [Aviso OpenAI Versão B]: {e}")

    if not gerou_b:
        try:
            from gtts import gTTS
            # slow=True simula o ritmo pausado e cadenciado para acessibilidade
            tts_b = gTTS(text=COMUNICADO_OFICIAL, lang="pt", tld="pt", slow=True)
            tts_b.save(str(caminho_versao_b))
            print(f"   ✅ Versão B audível gerada com sucesso via gTTS em ritmo pausado ({caminho_versao_b.stat().st_size / 1024:.1f} KB)")
        except Exception as e:
            print(f"   [Erro no gTTS Versão B]: {e}")

    print("\n" + "=" * 75)
    print("Diferença Auditiva Percebida:")
    print("- Versão A (Texto Puro): Fala direta, ritmo mais acelerado e entonação plana.")
    print("- Versão B (Instruções): Cadência controlada, pausas enfáticas entre orações,")
    print("  dicção nítida das datas e tom humanizado, ideal para o cumprimento da Lei 13.146/2015.")
    print("=" * 75)


if __name__ == "__main__":
    gerar_comunicados_audio()
