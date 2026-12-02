"""
Exemplo 01 - Prompt Básico contra Prompt Estruturado
Baseado na Aula 03 - Engenharia de Prompts (FIC DEV IA)

Demonstra o impacto da estruturação do prompt em Markdown
(Persona, Contexto, Tarefa, Formato, Critérios de Sucesso)
em comparação com um prompt genérico zero-shot.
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

MODELO = "meta-llama/Llama-3.1-8B-Instruct"

# Prompt Básico (Zero-shot vago)
prompt_basico = "Escreva um ofício respondendo a um cidadão sobre o pedido dele."

# Prompt Estruturado (Markdown completo com 5 blocos)
prompt_estruturado = """## Persona
Você é redator oficial da Secretaria de Administração.

## Contexto
O cidadão João Silva protocolou em 12/06/2026 o processo 2026/001234, solicitando cópia de contrato de manutenção predial. O processo está em análise na Procuradoria, com previsão de conclusão em 15 dias úteis.

## Tarefa
Redija o ofício de resposta informando o andamento e a previsão.

## Formato
- Número OF-ADMIN-0456/2026 e data por extenso
- Vocativo, três parágrafos de corpo e fecho de cortesia
- Máximo de 220 palavras
- Sem lacunas entre colchetes

## Critérios de sucesso
- Não afirmar nada que não conste do contexto acima
- Não prometer prazo diferente dos 15 dias úteis informados
- Não citar dispositivo legal que não tenha sido fornecido
"""

def testar_prompt(titulo, prompt):
    print(f"\n{'='*20} {titulo} {'='*20}")
    print(f"Tamanho do prompt: {len(prompt)} caracteres")
    inicio = time.time()
    try:
        resposta = client.chat.completions.create(
            model=MODELO,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.4,
            max_tokens=400,
        )
        tempo = time.time() - inicio
        tokens_saida = resposta.usage.completion_tokens
        conteudo = resposta.choices[0].message.content
        print(f"Tempo de execução: {tempo:.2f}s | Tokens de saída: {tokens_saida}")
        print("Conteúdo Gerado:\n")
        print(conteudo)
    except Exception as e:
        print(f"Erro na execução da API: {e}")

if __name__ == "__main__":
    print("Iniciando Exemplo 01: Prompt Básico vs Estruturado...")
    testar_prompt("1. PROMPT BÁSICO", prompt_basico)
    testar_prompt("2. PROMPT ESTRUTURADO", prompt_estruturado)
