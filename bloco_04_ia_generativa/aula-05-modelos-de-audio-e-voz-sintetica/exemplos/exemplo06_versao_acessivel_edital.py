"""
Exemplo 06 — Versão Acessível de Documento Público (Pipeline Duplo LLM + TTS)
FIC DEV IA - Bloco 04: IA Generativa | Aula 05: Modelos de Áudio e Voz Sintética

Objetivo:
- Demonstrar que acessibilidade governamental não é apenas ler texto jurídico denso.
- Implementar o fluxo em duas etapas:
    1. LLM reescreve em linguagem simples, ordem direta e datas/valores por extenso.
    2. TTS sintetiza o texto reescrito com voz clara, ritmo pausado e acolhedor.
- Explicar a regra anti-alucinação: "Não invente informação que não esteja no documento original".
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

EDITAL_EXEMPLO_DENSO = (
    "EDITAL Nº 42/2026 - SECAS. A Secretaria de Estado de Assistência Social torna público que, "
    "em consonância com a Lei 13.146/2015, encontram-se abertas as inscrições para concessão de subsídio "
    "de amparo financeiro extraordinário no montante de R$ 1.500,00 (mil e quinhentos reais). "
    "Os interessados deverão proceder ao cadastramento no período compreendido entre 01/10/2026 "
    "e 15/10/2026, mediante protocolo eletrônico ou presencial junto aos Centros de Referência de Assistência Social."
)


def simplificar_documento(documento: str) -> str:
    """Etapa 1: Reescreve em linguagem cidadã simples, com números e datas por extenso."""
    if not client:
        return (
            "A Secretaria de Assistência Social informa que estão abertas as inscrições "
            "para o auxílio financeiro no valor de mil e quinhentos reais. "
            "Você pode se inscrever do dia primeiro ao dia quinze de outubro de dois mil e vinte e seis. "
            "Procure o Centro de Referência de Assistência Social mais próximo ou faça o pedido pela internet."
        )

    prompt_sistema = (
        "Você reescreve documentos oficiais em linguagem simples, para leitura em voz alta a cidadãos. "
        "Use frases curtas, ordem direta e vocabulário comum. Escreva datas e valores por extenso. "
        "Não invente informação que não esteja no documento original."
    )

    try:
        resposta = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": prompt_sistema},
                {"role": "user", "content": documento},
            ],
            temperature=0.2,
        )
        return resposta.choices[0].message.content.strip()
    except Exception as e:
        print(f"[Aviso] Falha na simplificação com LLM: {e}")
        return (
            "A Secretaria de Assistência Social informa a abertura de auxílio financeiro "
            "de mil e quinhentos reais, de primeiro a quinze de outubro de dois mil e vinte e seis."
        )


def sintetizar_audio(texto: str, caminho_saida: Path) -> Path:
    """Etapa 2: Converte o texto simples em fala natural com gpt-4o-mini-tts ou gTTS."""
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)
    
    if client:
        instrucoes_estilo = (
            "Fale em português do Brasil, em ritmo pausado e com tom acolhedor, "
            "próprio de um informativo de utilidade pública para pessoas com deficiência visual."
        )
        try:
            with client.audio.speech.with_streaming_response.create(
                model="gpt-4o-mini-tts",
                voice="nova",
                input=texto,
                instructions=instrucoes_estilo,
                response_format="mp3",
            ) as resposta:
                resposta.stream_to_file(caminho_saida)
            return caminho_saida
        except Exception as e:
            print(f"[Aviso OpenAI TTS]: {e}")

    # Fallback para áudio sonoro real com gTTS
    try:
        from gtts import gTTS
        print("Gerando áudio audível em português com gTTS (voz acolhedora)...")
        tts = gTTS(text=texto, lang="pt", tld="com.br")
        tts.save(str(caminho_saida))
        print(f"✅ Áudio acessível gerado com sucesso: {caminho_saida.name} ({caminho_saida.stat().st_size / 1024:.1f} KB)")
    except Exception as e:
        print(f"[Erro gTTS]: {e}")

    return caminho_saida


if __name__ == "__main__":
    print("=" * 75)
    print("Exemplo 06: Versão Acessível de Documento Público (LLM + TTS)")
    print("=" * 75)

    print("\n1. Documento Original (Linguagem Jurídica Densa):")
    print(EDITAL_EXEMPLO_DENSO)

    print("\n2. Reescrita em Linguagem Cidadã Simples (LLM):")
    texto_acessivel = simplificar_documento(EDITAL_EXEMPLO_DENSO)
    print(texto_acessivel)

    arquivo_mp3 = diretorio_atual.parent / "mini_lab" / "audios" / "edital_acessivel_nova.mp3"
    print(f"\n3. Síntese de Voz Institucional (gpt-4o-mini-tts, voz 'nova')...")
    sintetizar_audio(texto_acessivel, arquivo_mp3)
    print(f"✅ Arquivo de áudio gerado: {arquivo_mp3.name}")
    print("=" * 75)
