"""
Mini LAB — Parte 1: Preparação do Áudio Simulado da Reunião
FIC DEV IA - Bloco 04: IA Generativa | Aula 05: Modelos de Áudio e Voz Sintética

Objetivo:
- Sintetizar uma gravação multiparticipante de reunião do Conselho Estadual de Educação
  com 3 falantes distintos, alternando vozes neurais:
    * Falante 1 (Presidente): voz 'onyx' (grave e formal)
    * Falante 2 (Relatora): voz 'nova' (feminina, clara e articulada)
    * Falante 3 (Vogal): voz 'cedar' (masculina natural)
- Gerar o arquivo 'mini_lab/audios/reuniao_conselho.mp3'.
- Gravar a transcrição canônica de referência ('transcricao_referencia.txt') para cálculo de WER.
"""

from pathlib import Path
import os
import io
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
diretorio_src = Path(__file__).parent
pasta_audios = diretorio_src.parent / "audios"
pasta_audios.mkdir(parents=True, exist_ok=True)

load_dotenv(diretorio_src.parent / ".env")
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key and not api_key.startswith("sua_chave") else None

# Roteiro oficial da reunião simulada (3 falantes distintos)
ROTEIRO_REUNIAO = [
    {
        "falante_nome": "Dr. Carlos Mendonça (Presidente)",
        "voz": "onyx",
        "texto": (
            "Bom dia. Declaro aberta a reunião ordinária do Conselho Estadual de Educação. "
            "A pauta de hoje traz dois itens, o calendário escolar e a aquisição de material didático."
        ),
    },
    {
        "falante_nome": "Dra. Helena Vasconcelos (Relatora)",
        "voz": "nova",
        "texto": (
            "Obrigada, Presidente. Pela relatoria, nossa proposta é iniciar o ano letivo em "
            "nove de fevereiro, garantindo o cumprimento dos duzentos dias letivos regulamentares."
        ),
    },
    {
        "falante_nome": "Prof. Marcos Antunes (Vogal)",
        "voz": "cedar",
        "texto": (
            "Com a palavra, Presidente. Concordo plenamente com a data de início, contudo "
            "solicito que a definição final sobre o recesso do meio do ano fique para a próxima semana."
        ),
    },
]


def gerar_audio_reuniao():
    caminho_mp3_final = pasta_audios / "reuniao_conselho.mp3"
    caminho_referencia = pasta_audios / "transcricao_referencia.txt"

    print("=" * 75)
    print("Mini LAB — Parte 1: Síntese de Reunião com Três Falantes")
    print("=" * 75)

    # 1. Salvar transcrição de referência
    linhas_ref = []
    for bloco in ROTEIRO_REUNIAO:
        linhas_ref.append(f"[{bloco['falante_nome']}] {bloco['texto']}")
    caminho_referencia.write_text("\n\n".join(linhas_ref), encoding="utf-8")
    print(f"📄 Transcrição canônica salva em: {caminho_referencia.name}")

    # 2. Síntese do áudio
    print("Iniciando geração de áudio com as falas dos 3 conselheiros...")

    if client:
        print("Sintetizando vozes neurais via OpenAI API (gpt-4o-mini-tts)...")
        fluxo_total_bytes = io.BytesIO()
        for idx, fala in enumerate(ROTEIRO_REUNIAO, start=1):
            print(f"  -> Falante {idx} ({fala['falante_nome']}) usando voz '{fala['voz']}'...")
            try:
                with client.audio.speech.with_streaming_response.create(
                    model="gpt-4o-mini-tts",
                    voice=fala["voz"],
                    input=fala["texto"],
                    instructions="Fale em português do Brasil em ritmo natural de reunião institucional.",
                    response_format="mp3",
                ) as resposta:
                    for chunk in resposta.iter_bytes():
                        fluxo_total_bytes.write(chunk)
            except Exception as e:
                print(f"     [Aviso na síntese OpenAI]: {e}")
                fluxo_total_bytes = io.BytesIO()
                break

        dados = fluxo_total_bytes.getvalue()
        if len(dados) > 1000:
            caminho_mp3_final.write_bytes(dados)
            print(f"✅ Gravação simulada gerada via OpenAI: {caminho_mp3_final.name} ({len(dados)/1024:.1f} KB)")
            return caminho_mp3_final

    # Fallback automático para síntese de áudio real gratuita com gTTS (em português brasileiro)
    print("Sintetizando áudio real audível em português brasileiro via motor TTS gratuito (gTTS)...")
    try:
        from gtts import gTTS
        dialogo_corrido = (
            "Doutor Carlos Mendonça, Presidente: "
            "Bom dia. Declaro aberta a reunião ordinária do Conselho Estadual de Educação. "
            "A pauta de hoje traz dois itens, o calendário escolar e a aquisição de material didático. "
            "Doutora Helena Vasconcelos, Relatora: "
            "Obrigada, Presidente. Pela relatoria, nossa proposta é iniciar o ano letivo em nove de fevereiro, "
            "garantindo o cumprimento dos duzentos dias letivos regulamentares. "
            "Professor Marcos Antunes, Vogal: "
            "Com a palavra, Presidente. Concordo plenamente com a data de início, "
            "contudo solicito que a definição final sobre o recesso do meio do ano fique para a próxima semana."
        )
        tts_completo = gTTS(text=dialogo_corrido, lang="pt", tld="com.br", slow=False)
        tts_completo.save(str(caminho_mp3_final))
        print(f"✅ Gravação sonora real gerada com sucesso: {caminho_mp3_final.name} ({caminho_mp3_final.stat().st_size / 1024:.1f} KB)")
        print(f"🔊 Você agora pode ouvir o diálogo completo abrindo o arquivo ou pelo player HTML!")
    except Exception as e:
        print(f"⚠️ Erro ao gerar com gTTS: {e}")
        caminho_mp3_final.write_bytes(b"ID3\x03\x00\x00\x00\x00\x00#SIMULATED_AUDIO_REUNIAO_CONSELHO#")

    return caminho_mp3_final


if __name__ == "__main__":
    gerar_audio_reuniao()
