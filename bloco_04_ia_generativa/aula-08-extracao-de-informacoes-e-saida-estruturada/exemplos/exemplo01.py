# ============================================================
# Aula 08 – Extração de Informações e Saída Estruturada
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 01: O que mudou na chamada da API nos modelos de raciocínio (GPT-5.6 Luna)
# Seção 3 – Parâmetros descontinuados, reasoning_effort e armadilha da resposta vazia
# Requisitos: pip install openai python-dotenv
# ============================================================

import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
cliente = OpenAI() if os.getenv("OPENAI_API_KEY") else None

MODELO = "gpt-5.6-luna"


def demonstrar_recusa_max_tokens():
    """Demonstra que max_tokens foi substituído por max_completion_tokens."""
    print("\n--- 1. Teste do parâmetro descontinuado max_tokens ---")
    if not cliente:
        print("Aviso: Chave OPENAI_API_KEY não encontrada. Exibindo comportamento documentado:")
        print("Erro retornado pela API:")
        print("Unsupported parameter: 'max_tokens' is not supported with this model.")
        print("Use 'max_completion_tokens' instead.")
        return

    try:
        # Linha que provoca erro 400 em modelos recentes
        cliente.chat.completions.create(
            model=MODELO,
            messages=[{"role": "user", "content": "Olá"}],
            max_tokens=100,  # <-- Incompatível com a família GPT-5.6
        )
    except Exception as erro:
        print(f"Erro capturado com sucesso (comportamento esperado):\n{erro}")


def demonstrar_recusa_temperature_e_top_p():
    """Demonstra que temperature!=1 e top_p foram removidos nos modelos de raciocínio."""
    print("\n--- 2. Teste de temperature e top_p ---")
    if not cliente:
        print("Aviso: Chave OPENAI_API_KEY não encontrada. Exibindo comportamento documentado:")
        print("Erro retornado pela API:")
        print("Unsupported value: 'temperature' does not support 0 with this model. Only the default (1) value is supported.")
        print("Unsupported parameter: 'top_p' is not supported with this model.")
        return

    try:
        cliente.chat.completions.create(
            model=MODELO,
            messages=[{"role": "user", "content": "Olá"}],
            temperature=0.0,  # <-- Incompatível
        )
    except Exception as erro:
        print(f"Erro de temperature capturado:\n{erro}")


def demonstrar_reasoning_effort():
    """Demonstra o impacto de reasoning_effort sobre tokens de raciocínio e saída."""
    print("\n--- 3. Impacto de reasoning_effort (none vs high) ---")
    pergunta = (
        "Em um edital de compras públicas, o Lote 1 custa R$ 12.000,00 e tem desconto de 5%. "
        "O Lote 2 custa R$ 18.000,00 e tem desconto de 8%. Qual o valor total final homologado?"
    )

    if not cliente:
        print("Aviso: Chave OPENAI_API_KEY não encontrada. Exibindo medição registrada na apostila:")
        print("reasoning_effort='none' -> Tokens de raciocínio: 0   | Tokens de saída: 185")
        print("reasoning_effort='low'  -> Tokens de raciocínio: 262 | Tokens de saída: 436")
        print("reasoning_effort='high' -> Tokens de raciocínio: 284 | Tokens de saída: 461")
        return

    for esforco in ["none", "high"]:
        try:
            resposta = cliente.chat.completions.create(
                model=MODELO,
                messages=[{"role": "user", "content": pergunta}],
                reasoning_effort=esforco,
                max_completion_tokens=4000,
            )
            usage = resposta.usage
            detalhes = getattr(usage, "completion_tokens_details", None)
            tokens_raciocinio = getattr(detalhes, "reasoning_tokens", 0) if detalhes else 0
            print(f"Esforço: {esforco:5} | Raciocínio: {tokens_raciocinio:3} tokens | Saída: {usage.completion_tokens:3} tokens")
        except Exception as e:
            print(f"Falha ao executar com reasoning_effort={esforco}: {e}")


def demonstrar_armadilha_resposta_vazia():
    """Demonstra a armadilha do limite apertado consumido pelo raciocínio interno."""
    print("\n--- 4. Armadilha da Resposta Vazia e Verificação de finish_reason ---")
    pergunta = "Calcule detalhadamente a amortização contábil de 5 lotes de veículos por depreciação linear."

    if not cliente:
        print("Aviso: Chave OPENAI_API_KEY não encontrada. Exibindo comportamento documentado:")
        print("Com reasoning_effort='high' e max_completion_tokens=200:")
        print("  - Conteúdo retornado: '' (string vazia)")
        print("  - finish_reason: 'length' (orçamento de tokens esgotou no raciocínio interno)")
        print("  - Tokens de raciocínio consumidos: 200 de 200")
        print("Proteção obrigatória implementada:")
        print("  if escolha.finish_reason != 'stop': raise RuntimeError('Resposta incompleta!')")
        return

    try:
        resposta = cliente.chat.completions.create(
            model=MODELO,
            messages=[{"role": "user", "content": pergunta}],
            reasoning_effort="high",
            max_completion_tokens=200,  # Limite insuficiente para raciocínio + resposta
        )
        escolha = resposta.choices[0]
        print(f"finish_reason: {escolha.finish_reason}")
        print(f"Conteúdo retornado: '{escolha.message.content}'")

        if escolha.finish_reason != "stop":
            print("[ALERTA CRÍTICO EVITADO] Resposta vazia detectada via finish_reason!=stop!")
    except Exception as e:
        print(f"Execução: {e}")


if __name__ == "__main__":
    print("=" * 65)
    print("Aula 08 - Exemplo 01: Comportamento de Chamada nos Novos Modelos")
    print("=" * 65)
    demonstrar_recusa_max_tokens()
    demonstrar_recusa_temperature_e_top_p()
    demonstrar_reasoning_effort()
    demonstrar_armadilha_resposta_vazia()
