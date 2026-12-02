# ============================================================
# Aula 08 – Extração de Informações e Saída Estruturada
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 02: JSON Mode — Garantia de Sintaxe, Não de Estrutura
# Seção 4 – Exigência da palavra 'json' e instabilidade das chaves
# Requisitos: pip install openai python-dotenv
# ============================================================

import json
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
cliente = OpenAI() if os.getenv("OPENAI_API_KEY") else None

MODELO = "gpt-5.6-luna"

NOTA_FISCAL_TEXTO = """
SECRETARIA DE ESTADO DE EDUCAÇÃO - SEDUC/MT
NOTA FISCAL DE SERVIÇOS ELETRÔNICA - NFS-e Nº 004821
Data de Emissão: 18/03/2026
Prestador: TECH INFORMÁTICA E SERVIÇOS LTDA
CNPJ: 07.234.567/0001-89
Natureza da Operação: Prestação de serviços de suporte técnico e manutenção de computadores.
Itens:
1. Suporte e manutenção de 15 microcomputadores - Qtd: 15 - Unitário: R$ 120,00 - Total: R$ 1.800,00
2. Instalação e configuração de ponto de rede - Qtd: 4 - Unitário: R$ 85,00 - Total: R$ 340,00
Valor Total da Nota: R$ 2.140,00
Observações: Pagamento em conta única do Fundo Estadual de Educação.
"""


def testar_exigencia_palavra_json():
    """Demonstra que JSON Mode exige a palavra 'json' nas mensagens."""
    print("\n--- 1. Teste da exigência formal da palavra 'json' ---")
    if not cliente:
        print("Aviso: Chave OPENAI_API_KEY não encontrada. Erro esperado da API:")
        print("'messages' must contain the word 'json' in some form, to use 'response_format' of type 'json_object'")
        return

    try:
        # Chamada sem a palavra 'json' no prompt
        cliente.chat.completions.create(
            model=MODELO,
            messages=[{"role": "user", "content": "Devolva um objeto estruturado com os dados da nota."}],
            response_format={"type": "json_object"},
            max_completion_tokens=2000,
        )
    except Exception as erro:
        print(f"Erro capturado com sucesso (ausência da palavra 'json'):\n{erro}")


def comparar_instrucao_generica_vs_especifica():
    """Compara chaves devolvidas com instrução genérica versus instrução específica."""
    print("\n--- 2. Comparação de chaves devolvidas no JSON Mode ---")
    chaves_esperadas = {"numero", "data_emissao", "fornecedor", "cnpj", "valor_total", "itens"}

    if not cliente:
        print("Aviso: Chave OPENAI_API_KEY não encontrada. Resultados do experimento registrado:")
        print("Instrução genérica ('extraia as informações relevantes em JSON'):")
        print("  - Chaves devolvidas: {'numero_nota', 'data', 'prestador', 'moeda', 'tipo_documento', 'valor_total'}")
        print("  - Problema: omitiu 'cnpj' e inventou 'moeda' e 'tipo_documento'.")
        print("Instrução específica com campos listados:")
        print("  - Chaves devolvidas: {'numero', 'data_emissao', 'fornecedor', 'cnpj', 'valor_total', 'itens'}")
        print("Conclusão: JSON Mode garante apenas sintaxe JSON válida. Quem define as chaves é o modelo!")
        return

    # Execução 1: Instrução genérica
    print("Executando com instrução genérica...")
    try:
        r1 = cliente.chat.completions.create(
            model=MODELO,
            messages=[
                {"role": "system", "content": "Você extrai dados de notas fiscais e responde em JSON."},
                {"role": "user", "content": f"Extraia as informações relevantes deste documento em JSON:\n\n{NOTA_FISCAL_TEXTO}"},
            ],
            response_format={"type": "json_object"},
            max_completion_tokens=3000,
        )
        dados1 = json.loads(r1.choices[0].message.content)
        chaves1 = set(dados1.keys())
        print(f"Chaves obtidas (genérica): {sorted(list(chaves1))}")
        print(f"Chaves faltantes: {chaves_esperadas - chaves1}")
        print(f"Chaves inventadas: {chaves1 - chaves_esperadas}")
    except Exception as e:
        print(f"Falha na execução genérica: {e}")

    # Execução 2: Instrução com campos listados
    print("\nExecutando com instrução específica...")
    try:
        r2 = cliente.chat.completions.create(
            model=MODELO,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Você extrai dados em JSON. Responda obrigatoriamente com as chaves: "
                        "numero, data_emissao, fornecedor, cnpj, valor_total, itens."
                    ),
                },
                {"role": "user", "content": f"Extraia os dados desta nota fiscal em JSON:\n\n{NOTA_FISCAL_TEXTO}"},
            ],
            response_format={"type": "json_object"},
            max_completion_tokens=3000,
        )
        dados2 = json.loads(r2.choices[0].message.content)
        chaves2 = set(dados2.keys())
        print(f"Chaves obtidas (específica): {sorted(list(chaves2))}")
    except Exception as e:
        print(f"Falha na execução específica: {e}")


if __name__ == "__main__":
    print("=" * 65)
    print("Aula 08 - Exemplo 02: Limitações do JSON Mode")
    print("=" * 65)
    testar_exigencia_palavra_json()
    comparar_instrucao_generica_vs_especifica()
