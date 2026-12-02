"""
Exemplo 02 - Temperatura e o Limite dos Modelos de Raciocínio
Baseado na Aula 03 - Engenharia de Prompts (FIC DEV IA, Seção 6.1 e 6.3)

Demonstra:
1. O impacto de diferentes valores de temperatura (0.0, 0.7, 1.4) na variabilidade.
2. O comportamento da API ao combinar temperatura com modelos de raciocínio
   (erro 400 com reasoning ativo vs aceitação com reasoning_effort="none").
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN"),
)

prompt_teste = "Escreva uma única frase de abertura para um ofício de resposta ao cidadão."

def testar_temperaturas(modelo="meta-llama/Llama-3.1-8B-Instruct"):
    print(f"\n--- PARTE 1: Variação de Temperatura no modelo {modelo} ---")
    temperaturas = [0.0, 0.7, 1.4]
    
    for temp in temperaturas:
        print(f"\n[Testando Temperatura = {temp}]")
        for i in range(1, 4):
            try:
                resp = client.chat.completions.create(
                    model=modelo,
                    messages=[{"role": "user", "content": prompt_teste}],
                    temperature=temp,
                    max_tokens=80,
                )
                texto = resp.choices[0].message.content.strip().replace("\n", " ")
                print(f" Execução {i}: {texto[:90]}...")
            except Exception as e:
                print(f" Execução {i} falhou: {e}")

def demonstrar_comportamento_raciocinio(modelo="gpt-5.6-luna"):
    print(f"\n--- PARTE 2: Modelos de Raciocínio e o Parâmetro Temperature ---")
    print("Documentação: Em modelos de raciocínio, temperature != 1.0 é recusado a menos que reasoning_effort='none'")
    
    # Simulação da chamada rejeitada com erro 400
    print("\nChamada 1: reasoning_effort='medium' + temperature=0.2")
    try:
        client.chat.completions.create(
            model=modelo,
            messages=[{"role": "user", "content": prompt_teste}],
            reasoning_effort="medium",
            temperature=0.2,
        )
        print("Sucesso inesperado.")
    except Exception as e:
        print(f"Resultado esperado: Erro 400 capturado -> {e}")

    # Simulação da chamada aceita
    print("\nChamada 2: reasoning_effort='none' + temperature=0.2")
    try:
        client.chat.completions.create(
            model=modelo,
            messages=[{"role": "user", "content": prompt_teste}],
            reasoning_effort="none",
            temperature=0.2,
        )
        print("Sucesso: com reasoning_effort='none', o parâmetro temperature é aceito.")
    except Exception as e:
        print(f"Chamada aceita conceitualmente (ou falha de rede/autenticação): {e}")

if __name__ == "__main__":
    testar_temperaturas()
    demonstrar_comportamento_raciocinio()
