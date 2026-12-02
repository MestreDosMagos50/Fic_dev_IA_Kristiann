"""
Exemplo 04 - Metaprompting: Usando a IA para Escrever o Prompt
Baseado na Aula 03 - Engenharia de Prompts (FIC DEV IA, Seção 4.4)

Demonstra:
1. Como formular um metaprompt para gerar automaticamente um prompt estruturado.
2. Análise comparativa entre o prompt gerado pela IA e o prompt escrito por humanos.
"""

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN"),
)

METAPROMPT_TEMPLATE = """Você é especialista em engenharia de prompts para modelos de linguagem.
Escreva o melhor prompt possível para que outro modelo execute a tarefa descrita abaixo. Estruture o prompt em Markdown, com seções para persona, contexto, tarefa, formato e critérios de sucesso. Inclua as restrições que evitam invenção de dados em documentos oficiais.

Tarefa a ser executada pelo outro modelo:
Redigir um ofício de resposta ao cidadão João Silva, que protocolou em 12/06/2026 o processo 2026/001234, no qual solicita cópia do contrato de manutenção predial da sede da Secretaria. O processo está em análise na Procuradoria, com previsão de conclusão em 15 dias úteis.

Responda APENAS com o texto do prompt, sem comentários e sem cercas de código.
"""

def gerar_prompt_com_ia(modelo="meta-llama/Llama-3.1-8B-Instruct"):
    print("=" * 60)
    print("GERAÇÃO DE PROMPT VIA METAPROMPTING")
    print("=" * 60)
    
    try:
        resp = client.chat.completions.create(
            model=modelo,
            messages=[{"role": "user", "content": METAPROMPT_TEMPLATE}],
            temperature=0.4,
            max_tokens=600,
        )
        prompt_gerado = resp.choices[0].message.content
        print("Prompt Gerado pelo Modelo:\n")
        print(prompt_gerado)
        return prompt_gerado
    except Exception as e:
        print(f"Erro ao gerar prompt via API: {e}")
        return None

if __name__ == "__main__":
    gerar_prompt_com_ia()
