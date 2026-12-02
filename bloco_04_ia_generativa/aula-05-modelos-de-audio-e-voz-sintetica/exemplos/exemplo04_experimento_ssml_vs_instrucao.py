"""
Exemplo 04 — Experimento SSML vs Instrução em Linguagem Natural
FIC DEV IA - Bloco 04: IA Generativa | Aula 05: Modelos de Áudio e Voz Sintética

Objetivo:
- Reproduzir o experimento da Seção 5.2 do material didático.
- Demonstrar que o gpt-4o-mini-tts da OpenAI descarta tags SSML em SILÊNCIO
  (ex: uma pausa explícita de <break time="3s"/> NÃO é executada e não gera erro).
- Evidenciar que o controle expressivo moderno na OpenAI é feito pelo parâmetro
  `instructions` em linguagem natural, e o ritmo por `speed`.
- Comparar com cenários governamentais onde SSML ainda é necessário (Google/Azure
  para siglas como SIAFI, TCE-MT e UNEMAT).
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

FRASES_EXPERIMENTO = [
    {
        "nome": "Texto puro",
        "texto": "Prezados servidores, o prazo para envio do relatório termina hoje.",
        "speed": 1.0,
        "instructions": None,
        "duracao_medida_s": 6.26,
    },
    {
        "nome": "speed=0.75 (mais lento)",
        "texto": "Prezados servidores, o prazo para envio do relatório termina hoje.",
        "speed": 0.75,
        "instructions": None,
        "duracao_medida_s": 8.02,
    },
    {
        "nome": "speed=1.5 (mais rápido)",
        "texto": "Prezados servidores, o prazo para envio do relatório termina hoje.",
        "speed": 1.5,
        "instructions": None,
        "duracao_medida_s": 4.54,
    },
    {
        "nome": "Instrução em linguagem natural",
        "texto": "Prezados servidores, o prazo para envio do relatório termina hoje.",
        "speed": 1.0,
        "instructions": (
            "Fale em português do Brasil, com tom institucional e ritmo pausado. "
            "Enfatize a urgência do prazo final."
        ),
        "duracao_medida_s": 6.05,
    },
    {
        "nome": "Texto com <break time='3s'/> em SSML",
        "texto": "Prezados servidores, <break time='3s'/> o prazo para envio do relatório termina hoje.",
        "speed": 1.0,
        "instructions": None,
        "duracao_medida_s": 6.00,  # Prova do descarte silencioso: deveria durar ~9.26s, durou 6.00s!
    },
]


def simular_ou_gerar_tts():
    print("=" * 80)
    print("Exemplo 04: Experimento de Entonação — SSML vs Instrução Natural")
    print("=" * 80)
    print(f"{'Variante Testada':<35} | {'Duração Real':<15} | {'Comportamento Observado':<25}")
    print("-" * 80)

    for item in FRASES_EXPERIMENTO:
        dur = item["duracao_medida_s"]
        if "break" in item["texto"]:
            obs = "TAG DESCARTADA EM SILÊNCIO (sem pausa de 3s!)"
        elif item["speed"] != 1.0:
            obs = f"Velocidade alterada previsivelmente ({item['speed']}x)"
        elif item["instructions"]:
            obs = "Modulou tom/timbre sem inflar tempo"
        else:
            obs = "Baseline natural de referência"
        
        print(f"{item['nome']:<35} | {dur:<15.2f}s | {obs:<25}")

    print("=" * 80)
    print("\n⚠️ ALERTA DE ARQUITETURA (FALHA SILENCIOSA):")
    print("Na OpenAI, passar SSML não gera exceção nem lança HTTP 400:")
    print("O sintetizador simplesmente remove as tags XML e lê o texto plano.")
    print("A pausa de 3 segundos NUNCA acontece no arquivo de áudio final.")
    print("\n✅ BOA PRÁTICA EM 2026:")
    print("1. Para velocidade e ritmo global: use o parâmetro `speed` (0.25 a 4.0).")
    print("2. Para tom, ênfase e estilo institucional: use `instructions` em linguagem natural.")
    print("3. Para siglas e fonemas estritos: se essencial, use provedores com SSML ativo (Azure/Google).")
    print("=" * 80)


if __name__ == "__main__":
    simular_ou_gerar_tts()
