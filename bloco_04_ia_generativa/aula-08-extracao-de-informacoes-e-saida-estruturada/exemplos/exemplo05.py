# ============================================================
# Aula 08 – Extração de Informações e Saída Estruturada
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 05: Do Esquema à Conferência — Validação de Regras de Negócio
# Seção 7 – O esquema garante a forma; o código garante a verdade
# Requisitos: pip install openai pydantic python-dotenv
# ============================================================

import os
import re
from typing import Literal, Optional
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()
cliente = OpenAI() if os.getenv("OPENAI_API_KEY") else None

MODELO = "gpt-5.6-luna"


# ------------------------------------------------------------
# 1. Esquema Pydantic (Camada 1: Validação Estrutural)
# ------------------------------------------------------------
class ItemNotaFiscal(BaseModel):
    """Item individual constante na nota fiscal."""

    descricao: str = Field(description="Descrição do produto ou serviço")
    quantidade: int = Field(description="Quantidade do item")
    valor_unitario: float = Field(description="Valor unitário em reais")
    valor_total: float = Field(description="Valor total do item em reais")


class NotaFiscal(BaseModel):
    """Dados estruturados da nota fiscal."""

    numero: str = Field(description="Número da nota fiscal")
    data_emissao: str = Field(description="Data de emissão no formato DD/MM/AAAA")
    fornecedor: str = Field(description="Razão social do fornecedor")
    cnpj: str = Field(description="CNPJ do fornecedor, com pontuação")
    natureza: Literal["material_consumo", "material_permanente", "servico"] = Field(
        description="Natureza predominante da despesa"
    )
    itens: list[ItemNotaFiscal] = Field(description="Lista de itens da nota")
    valor_total: float = Field(description="Valor total da nota fiscal em reais")
    observacoes: Optional[str] = Field(
        default=None, description="Observações adicionais, quando houver"
    )


# ------------------------------------------------------------
# 2. Funções de Validação de Domínio (Camada 2: Regras de Negócio)
# ------------------------------------------------------------
def cnpj_valido(cnpj: str) -> bool:
    """Valida o CNPJ calculando os dígitos verificadores (Módulo 11 da Receita Federal)."""
    numeros = [int(digito) for digito in re.sub(r"\D", "", cnpj)]
    if len(numeros) != 14:
        return False

    # Elimina números com todos os dígitos iguais (ex: 11.111.111/1111-11)
    if len(set(numeros)) == 1:
        return False

    # Primeiro dígito verificador
    multiplicadores_1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma_1 = sum(num * peso for num, peso in zip(numeros[:12], multiplicadores_1))
    resto_1 = soma_1 % 11
    digito_1 = 0 if resto_1 < 2 else 11 - resto_1
    if numeros[12] != digito_1:
        return False

    # Segundo dígito verificador
    multiplicadores_2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    soma_2 = sum(num * peso for num, peso in zip(numeros[:13], multiplicadores_2))
    resto_2 = soma_2 % 11
    digito_2 = 0 if resto_2 < 2 else 11 - resto_2
    return numeros[13] == digito_2


def conferir(nota: NotaFiscal) -> list[str]:
    """Aplica as regras que dependem do domínio, e não do formato estrutural."""
    alertas = []

    # Regra 1: Validação do CNPJ do fornecedor
    if not cnpj_valido(nota.cnpj):
        alertas.append(f"CNPJ inválido (dígito verificador incorreto): {nota.cnpj}")

    # Regra 2: Padrão estrito de data DD/MM/AAAA
    if not re.fullmatch(r"\d{2}/\d{2}/\d{4}", nota.data_emissao):
        alertas.append(f"Data fora do padrão DD/MM/AAAA: {nota.data_emissao}")

    # Regra 3: Consistência aritmética (soma dos itens vs total declarado)
    soma_itens = round(sum(item.valor_total for item in nota.itens), 2)
    if abs(soma_itens - nota.valor_total) > 0.01:
        alertas.append(
            f"Soma dos itens (R$ {soma_itens:.2f}) difere do total declarado (R$ {nota.valor_total:.2f})"
        )

    return alertas


# ------------------------------------------------------------
# 3. Documentos de Teste Preparados para a Aula
# ------------------------------------------------------------
LOTE_NOTAS = [
    {
        "id": "Nota 1 (Válida)",
        "texto": """
        NOTA FISCAL Nº 101 - FORNECEDOR: COMERCIAL PAPEL LTDA
        CNPJ: 14.892.341/0001-23 - DATA: 10/03/2026
        Natureza: material_consumo
        Itens:
        - 10 Resmas de Papel A4 - Unit: R$ 30,00 - Total: R$ 300,00
        - 5 Toners de Impressora - Unit: R$ 150,00 - Total: R$ 750,00
        Total da Nota: R$ 1.050,00
        """,
    },
    {
        "id": "Nota 2 (Erro de Cálculo / Divergência de Itens)",
        "texto": """
        NOTA FISCAL Nº 102 - FORNECEDOR: COMERCIAL PAPEL LTDA
        CNPJ: 14.892.341/0001-23 - DATA: 12/03/2026
        Natureza: material_consumo
        Itens:
        - 8 Resmas de Papel A4 - Unit: R$ 32,00 - Total: R$ 256,00
        - 3 Toners de Impressora - Unit: R$ 145,00 - Total: R$ 435,00
        - 2 Caixas de Canetas - Unit: R$ 100,00 - Total: R$ 200,00
        Total Declarado da Nota: R$ 1.050,00
        """,  # Soma dos itens = 256 + 435 + 200 = R$ 891,00 != R$ 1.050,00 declarados
    },
    {
        "id": "Nota 3 (CNPJ com Dígito Verificador Inválido)",
        "texto": """
        NOTA FISCAL Nº 103 - FORNECEDOR: CONSULTORIA E TREINAMENTO MT LTDA
        CNPJ: 11.222.333/0001-99 - DATA: 15/03/2026
        Natureza: servico
        Itens:
        - Curso de Capacitação em Gestão Pública - Unit: R$ 4.500,00 - Total: R$ 4.500,00
        Total Declarado da Nota: R$ 4.500,00
        """,  # CNPJ com dígito verificador incorreto
    },
]


def processar_lote_com_conferencia():
    """Processa o lote com isolamento de falhas por documento."""
    print("\n--- Processamento do Lote de Notas com Conferência de Negócio ---")

    for doc in LOTE_NOTAS:
        identificador = doc["id"]
        texto = doc["texto"]
        print(f"\n>>> Processando: {identificador}")

        try:
            if not cliente:
                # Simulação para execução didática sem necessidade de chave
                if "Nota 1" in identificador:
                    nota = NotaFiscal(
                        numero="101",
                        data_emissao="10/03/2026",
                        fornecedor="COMERCIAL PAPEL LTDA",
                        cnpj="14.892.341/0001-23",
                        natureza="material_consumo",
                        itens=[
                            ItemNotaFiscal(descricao="Resmas", quantidade=10, valor_unitario=30.0, valor_total=300.0),
                            ItemNotaFiscal(descricao="Toners", quantidade=5, valor_unitario=150.0, valor_total=750.0),
                        ],
                        valor_total=1050.0,
                    )
                elif "Nota 2" in identificador:
                    nota = NotaFiscal(
                        numero="102",
                        data_emissao="12/03/2026",
                        fornecedor="COMERCIAL PAPEL LTDA",
                        cnpj="14.892.341/0001-23",
                        natureza="material_consumo",
                        itens=[
                            ItemNotaFiscal(descricao="Resmas", quantidade=8, valor_unitario=32.0, valor_total=256.0),
                            ItemNotaFiscal(descricao="Toners", quantidade=3, valor_unitario=145.0, valor_total=435.0),
                            ItemNotaFiscal(descricao="Canetas", quantidade=2, valor_unitario=100.0, valor_total=200.0),
                        ],
                        valor_total=1050.0,
                    )
                else:
                    nota = NotaFiscal(
                        numero="103",
                        data_emissao="15/03/2026",
                        fornecedor="CONSULTORIA E TREINAMENTO MT LTDA",
                        cnpj="11.222.333/0001-99",
                        natureza="servico",
                        itens=[
                            ItemNotaFiscal(descricao="Curso", quantidade=1, valor_unitario=4500.0, valor_total=4500.0),
                        ],
                        valor_total=4500.0,
                    )
            else:
                resposta = cliente.chat.completions.parse(
                    model=MODELO,
                    messages=[
                        {
                            "role": "system",
                            "content": "Extraia dados de notas fiscais com fidelidade.",
                        },
                        {"role": "user", "content": f"Extraia os dados desta nota fiscal:\n\n{texto}"},
                    ],
                    response_format=NotaFiscal,
                    max_completion_tokens=8000,
                )
                msg = resposta.choices[0].message
                if msg.refusal:
                    raise RuntimeError(f"Recusa do modelo: {msg.refusal}")
                nota = msg.parsed

            # Aplicação da segunda camada: Regras de Negócio
            alertas = conferir(nota)

            if not alertas:
                print(f" [SITUAÇÃO: APROVADA] Nenhuma inconformidade encontrada.")
                print(f"      Fornecedor: {nota.fornecedor} | Total: R$ {nota.valor_total:.2f}")
            else:
                print(f" [SITUAÇÃO: RETIDA] {len(alertas)} inconformidade(s) detectada(s):")
                for alerta in alertas:
                    print(f"      - {alerta}")

        except Exception as erro:
            # Isolamento estrito de falha: erro em um documento NUNCA derruba o lote
            print(f" [FALHA NO DOCUMENTO]: {type(erro).__name__} - {erro}")


if __name__ == "__main__":
    print("=" * 65)
    print("Aula 08 - Exemplo 05: Validação de Regras de Negócio e Lote")
    print("=" * 65)
    processar_lote_com_conferencia()
