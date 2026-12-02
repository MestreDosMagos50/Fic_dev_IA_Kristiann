"""
Exemplo 07 — Da Gravação à Ata: Diarização de Falantes e Minuta com Salvaguardas
FIC DEV IA - Bloco 04: IA Generativa | Aula 05: Modelos de Áudio e Voz Sintética

Objetivo:
- Demonstrar o fluxo completo de transformação de gravação de conselho em ata:
  1. Separação de falantes (Diarização) com `gpt-4o-transcribe-diarize`.
  2. Uso obrigatório de chunking_strategy="auto" para evitar erro 400.
  3. Geração de minuta via LLM com prompt de conformidade pública.
  4. Salvaguarda explícita: inclusão de '[a confirmar]' para itens não votados formalmente.
  5. Princípio da responsabilidade do servidor público e auditoria humana.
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

SEGMENTOS_DIARIZADOS_SIMULADOS = [
    {
        "speaker": "Speaker A",
        "start": 0.0,
        "end": 5.5,
        "text": "Bom dia a todos os conselheiros. Declaro aberta a reunião ordinária do Conselho Estadual de Educação.",
    },
    {
        "speaker": "Speaker A",
        "start": 5.8,
        "end": 12.2,
        "text": "Temos dois itens prioritários em nossa pauta: a definição do calendário escolar de 2026 e a compra de livros didáticos.",
    },
    {
        "speaker": "Speaker B",
        "start": 12.8,
        "end": 21.0,
        "text": "Pela relatoria, proponho que as aulas comecem em nove de fevereiro, permitindo o cumprimento dos duzentos dias letivos.",
    },
    {
        "speaker": "Speaker C",
        "start": 21.5,
        "end": 31.0,
        "text": "De acordo quanto à data inicial. Contudo, solicito que a decisão final sobre o recesso de julho fique para a próxima semana.",
    },
]


def diarizar_audio(caminho_audio: Path) -> list:
    """
    Executa diarização na OpenAI usando gpt-4o-transcribe-diarize.
    Nota: chunking_strategy="auto" é mandatória para evitar erro 400.
    """
    if not client or not caminho_audio.exists():
        return SEGMENTOS_DIARIZADOS_SIMULADOS

    try:
        with open(caminho_audio, "rb") as arquivo:
            resposta = client.audio.transcriptions.create(
                model="gpt-4o-transcribe-diarize",
                file=arquivo,
                response_format="diarized_json",
                chunking_strategy="auto",
            )
            return resposta.segments
    except Exception as e:
        print(f"[Aviso] Diarização via API não disponível ({e}). Utilizando segmentos de referência.")
        return SEGMENTOS_DIARIZADOS_SIMULADOS


def gerar_minuta_ata(segmentos: list) -> str:
    """Gera minuta oficial em linguagem formal, proibindo alucinações de decisões não tomadas."""
    dialogo = "\n".join([f"[{s['speaker']}] {s['text']}" for s in segmentos])
    
    prompt_sistema = (
        "Você redige atas de reunião de órgãos públicos brasileiros. "
        "Use linguagem formal e impessoal. Registre apenas o que consta da transcrição; "
        "não invente participantes, números nem decisões. "
        "Quando um dado necessário ou deliberação final não estiver na transcrição, escreva [a confirmar]."
    )

    if not client:
        return (
            "MINUTA DE ATA — REUNIÃO ORDINÁRIA DO CONSELHO ESTADUAL DE EDUCAÇÃO\n\n"
            "Aos [a confirmar] dias do mês de [a confirmar], reuniu-se ordinariamente o Conselho Estadual de Educação.\n\n"
            "1. ABERTURA E PAUTA: A presidência declarou aberta a sessão, apresentando como itens de pauta o "
            "calendário escolar para o ano letivo de 2026 e a aquisição de material didático.\n\n"
            "2. DELIBERAÇÕES:\n"
            "- Início do ano letivo: Proposto para 09 de fevereiro pela relatoria, com concordância quanto à data inicial.\n"
            "- Recesso escolar de julho: Proposta postergação da deliberação para a próxima semana [a confirmar homologação].\n"
            "- Aquisição de material didático: Pauta anunciada na abertura, mas sem debate registrado na transcrição [a confirmar].\n\n"
            "Documento gerado com auxílio de IA. Sujeito à conferência da lista de presença e assinatura da autoridade competente."
        )

    try:
        resposta = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": prompt_sistema},
                {"role": "user", "content": f"Transcrição da reunião:\n{dialogo}"},
            ],
            temperature=0.1,
        )
        return resposta.choices[0].message.content.strip()
    except Exception as e:
        print(f"[Aviso] Erro no LLM: {e}")
        return "Minuta indisponível."


if __name__ == "__main__":
    print("=" * 80)
    print("Exemplo 07: Diarização de Falantes e Minuta de Ata com Salvaguardas")
    print("=" * 80)

    audio_teste = diretorio_atual.parent / "mini_lab" / "audios" / "reuniao_conselho.mp3"
    
    print("\n1. Executando Diarização do Áudio...")
    segmentos = diarizar_audio(audio_teste)
    for seg in segmentos:
        spk = seg.get("speaker", "Falante")
        st = seg.get("start", 0.0)
        txt = seg.get("text", "")
        print(f"[{spk}] ({st:.1f}s) — {txt}")

    print("\n2. Gerando Minuta Oficial com Salvaguarda '[a confirmar]'...")
    minuta = gerar_minuta_ata(segmentos)
    print("\n--- MINUTA PRODUZIDA ---")
    print(minuta)
    print("=" * 80)
    print("⚠️ IMPORTANTE (Governança e Responsabilidade Legal):")
    print("A minuta produzida por IA é estritamente INSUMO DE TRABALHO.")
    print("A ata somente ganha validade jurídica como ato administrativo após conferência,")
    print("revisão e assinatura pelo servidor ou secretário competente.")
    print("=" * 80)
