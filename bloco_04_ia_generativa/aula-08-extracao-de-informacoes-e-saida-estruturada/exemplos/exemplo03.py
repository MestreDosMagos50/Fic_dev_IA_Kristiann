# ============================================================
# Aula 08 – Extração de Informações e Saída Estruturada
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 03: Structured Outputs com Pydantic e chamada .parse()
# Seção 5 – Esquema como contrato, autocompletar e verificação de refusal
# Requisitos: pip install openai pydantic python-dotenv
# ============================================================

import os
from typing import Literal, Optional
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

load_dotenv()
cliente = OpenAI() if os.getenv("OPENAI_API_KEY") else None

MODELO = "gpt-5.6-luna"


# ------------------------------------------------------------
# Declaração do Esquema via Pydantic (Contrato de Dados)
# ------------------------------------------------------------
class ItemNotaFiscal(BaseModel):
    """Representa um item da nota fiscal."""

    descricao: str = Field(description="Descrição do produto ou serviço")
    quantidade: int = Field(description="Quantidade do item")
    valor_unitario: float = Field(description="Valor unitário em reais")
    valor_total: float = Field(description="Valor total do item em reais")


class NotaFiscal(BaseModel):
    """Dados extraídos de uma nota fiscal de fornecimento à administração pública."""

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


NOTA_EXEMPLO = """
GOVERNO DO ESTADO DE MATO GROSSO
SECRETARIA DE ESTADO DE EDUCAÇÃO - SEDUC
DANFE / NOTA FISCAL Nº 001928 - SÉRIE 1
Data de Emissão: 25/04/2026
Fornecedor: PAPELARIA E DISTRIBUIDORA MATOGROSSENSE LTDA
CNPJ: 14.892.341/0001-44
Itens Faturados:
1. Resma de Papel A4 75g (cx c/ 10) - Quantidade: 50 - Unit: R$ 32,00 - Total: R$ 1.600,00
2. Caixa de Caneta Esferográfica Azul c/ 50 - Quantidade: 10 - Unit: R$ 45,00 - Total: R$ 450,00
Valor Total dos Produtos: R$ 2.050,00
Observações: Material entregue na sede da Diretoria Regional de Educação de Cuiabá.
"""


def extrair_nota_com_parse():
    """Executa a extração garantida utilizando Structured Outputs."""
    print("\n--- Extração Estruturada com client.chat.completions.parse ---")

    if not cliente:
        print("Aviso: Chave OPENAI_API_KEY não configurada. Simulando resultado tipado com o esquema Pydantic:")
        # Demonstração do objeto tipado Pydantic construído
        nota_simulada = NotaFiscal(
            numero="001928",
            data_emissao="25/04/2026",
            fornecedor="PAPELARIA E DISTRIBUIDORA MATOGROSSENSE LTDA",
            cnpj="14.892.341/0001-44",
            natureza="material_consumo",
            itens=[
                ItemNotaFiscal(descricao="Resma de Papel A4 75g (cx c/ 10)", quantidade=50, valor_unitario=32.0, valor_total=1600.0),
                ItemNotaFiscal(descricao="Caixa de Caneta Esferográfica Azul c/ 50", quantidade=10, valor_unitario=45.0, valor_total=450.0),
            ],
            valor_total=2050.0,
            observacoes="Material entregue na sede da Diretoria Regional de Educação de Cuiabá.",
        )
        print(f"Objeto instanciado: {type(nota_simulada).__name__}")
        print(f"Fornecedor: {nota_simulada.fornecedor}")
        print(f"Natureza: {nota_simulada.natureza} (Enum tipado)")
        print(f"Valor Total: R$ {nota_simulada.valor_total:.2f}")
        print(f"Quantidade de Itens: {len(nota_simulada.itens)}")
        return nota_simulada

    try:
        resposta = cliente.chat.completions.parse(
            model=MODELO,
            messages=[
                {
                    "role": "system",
                    "content": "Extraia informações de notas fiscais com precisão, sem inferir dados ausentes.",
                },
                {"role": "user", "content": f"Extraia os dados desta nota fiscal:\n\n{NOTA_EXEMPLO}"},
            ],
            response_format=NotaFiscal,
            max_completion_tokens=8000,
        )

        mensagem = resposta.choices[0].message

        # Verificação mandatória de recusa por segurança
        if mensagem.refusal:
            raise RuntimeError(f"Pedido recusado pelo modelo: {mensagem.refusal}")

        nota: NotaFiscal = mensagem.parsed
        print(f"Extração concluída com sucesso!")
        print(f"Fornecedor: {nota.fornecedor}")
        print(f"CNPJ: {nota.cnpj}")
        print(f"Natureza: {nota.natureza}")
        print(f"Valor Total: R$ {nota.valor_total:.2f}")
        print(f"Número de Itens: {len(nota.itens)}")
        for idx, item in enumerate(nota.itens, start=1):
            print(f"  Item {idx}: {item.descricao} | Qtd: {item.quantidade} | Total: R$ {item.valor_total:.2f}")
        return nota
    except Exception as erro:
        print(f"Erro na extração: {erro}")
        return None


if __name__ == "__main__":
    print("=" * 65)
    print("Aula 08 - Exemplo 03: Structured Outputs com Pydantic")
    print("=" * 65)
    extrair_nota_com_parse()
