# ==============================================================================
# Aula 08 — Mini LAB: Extração de Informações e Saída Estruturada
# Parte 2: Esquema Próprio de Dados com Pydantic (Nota de Empenho Orçamentário)
# ==============================================================================

from typing import Literal, Optional
from pydantic import BaseModel, Field


class ItemEmpenho(BaseModel):
    """Representa a subestrutura de um item orçamentário liquidado/empenhado."""

    numero_item: int = Field(
        description="Número de ordem sequencial do item no documento, iniciando em 1."
    )
    descricao: str = Field(
        description="Descrição detalhada do material de consumo, permanente ou serviço discriminado."
    )
    quantidade: int = Field(
        description="Quantidade física de unidades adquiridas do item (número inteiro positivo)."
    )
    valor_unitario: float = Field(
        description="Valor monetário unitário do item em moeda corrente (reais), sem o símbolo R$ (ex: 32.50)."
    )
    valor_total: float = Field(
        description="Valor monetário total da linha do item em reais, equivalente à quantidade vezes valor unitário."
    )


class NotaEmpenho(BaseModel):
    """Contrato de dados formal para extração de Notas de Empenho da Administração Pública."""

    numero_empenho: str = Field(
        description="Código identificador do empenho no formato oficial do SIAFIC (ex: 2026NE00142)."
    )
    data_emissao: str = Field(
        description="Data de emissão oficial do documento administrativo, estritamente no formato DD/MM/AAAA."
    )
    unidade_gestora: str = Field(
        description="Identificação formal da Unidade Gestora Orçamentária emitente (ex: Secretaria de Estado de Educação - SEDUC-MT)."
    )
    credor_nome: str = Field(
        description="Razão social corporativa ou nome civil completo do fornecedor/prestador contratado."
    )
    credor_cnpj: str = Field(
        description="CNPJ completo do fornecedor incluindo obrigatoriamente a pontuação (XX.XXX.XXX/XXXX-XX)."
    )
    tipo_empenho: Literal["ordinario", "estimativo", "global"] = Field(
        description="Classificação legal da execução da despesa orçamentária: "
        "'ordinario' para pagamento único e valor exato; "
        "'estimativo' para despesas de valor não previamente fixável; "
        "'global' para despesas contratuais com parcelamento."
    )
    modalidade_licitacao: Literal["pregao_eletronico", "dispensa", "inexigibilidade", "concorrencia"] = Field(
        description="Enquadramento do procedimento de contratação conforme a Lei nº 14.133/2021: "
        "'pregao_eletronico', 'dispensa', 'inexigibilidade' ou 'concorrencia'."
    )
    itens: list[ItemEmpenho] = Field(
        description="Lista estruturada contendo todos os subobjetos de itens empenhados discriminados no documento."
    )
    valor_total_empenho: float = Field(
        description="Valor financeiro total consolidado do empenho em reais, expresso como ponto flutuante."
    )
    observacoes: Optional[str] = Field(
        default=None,
        description="Informações complementares, notas de rodapé, número do processo SEI ou justificativas anexas. "
        "Deve ser preenchido como null (None) caso não conste no documento.",
    )
