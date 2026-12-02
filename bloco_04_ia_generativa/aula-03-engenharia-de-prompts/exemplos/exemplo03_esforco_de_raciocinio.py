"""
Exemplo 03 - Esforço de Raciocínio e Custo de Tokens
Baseado na Aula 03 - Engenharia de Prompts (FIC DEV IA, Seção 4.3 e Seção 6.3)

Demonstra a comparação entre:
1. Modelo sem raciocínio (reasoning_effort="none")
2. Prompt com CoT explícito ("pense passo a passo")
3. Raciocínio interno em nível alto (reasoning_effort="high")
em um problema de cálculo de saldo de ata de registro de preços.
"""

import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN"),
)

problema_ata = """
Uma ata de registro de preços foi homologada com o valor total de R$ 1.200.000,00 para aquisição de papel A4.
No primeiro trimestre foram empenhados R$ 320.000,00 e liquidados R$ 280.000,00.
No segundo trimestre foram empenhados R$ 450.000,00, dos quais R$ 50.000,00 foram cancelados antes da liquidação.
Qual é o saldo remanescente disponível para novos empenhos nesta ata?
Apresente o valor final e a memória de cálculo.
"""

configuracoes = [
    {
        "nome": "Sem raciocínio nativo",
        "prompt": problema_ata,
        "reasoning_effort": "none",
    },
    {
        "nome": "Cadeia de raciocínio no prompt ('pense passo a passo')",
        "prompt": problema_ata + "\nPense passo a passo antes de dar a resposta final.",
        "reasoning_effort": "none",
    },
    {
        "nome": "Raciocínio interno alto (reasoning_effort='high')",
        "prompt": problema_ata,
        "reasoning_effort": "high",
    },
]

def executar_experimento(modelo="gpt-5.6-luna"):
    print("=" * 60)
    print("EXPERIMENTO: CUSTO DE TOKENS E ESFORÇO DE RACIOCÍNIO")
    print("=" * 60)
    
    for config in configuracoes:
        print(f"\nConfiguração: {config['nome']}")
        inicio = time.time()
        try:
            params = {
                "model": modelo,
                "messages": [{"role": "user", "content": config["prompt"]}],
            }
            if config["reasoning_effort"] != "none":
                params["reasoning_effort"] = config["reasoning_effort"]
            else:
                params["temperature"] = 0.2

            resp = client.chat.completions.create(**params)
            duracao = time.time() - inicio
            tokens = resp.usage.total_tokens if resp.usage else "N/A"
            print(f" Tempo: {duracao:.2f}s | Tokens consumidos: {tokens}")
            print(f" Resposta: {resp.choices[0].message.content.strip()[:150]}...")
        except Exception as e:
            print(f" Nota de execução da API: {e}")
            print(" (Dados de referência da apostila: sem raciocínio=553 tokens/10.1s; CoT no prompt=649 tokens/10.6s; raciocínio alto=1.120 tokens/16.7s)")

if __name__ == "__main__":
    executar_experimento()
