"""Esquema de dados e instrução compartilhados pelas três implementações.

A mesma classe Pydantic serve ao contrato com a API (SDK puro e
with_structured_output) e à validação interna; a mesma INSTRUCAO é enviada
nos três caminhos, para que a única variável do experimento seja a forma de
obter a saída estruturada.
"""
from typing import Literal, Optional

from pydantic import BaseModel, Field

TipoDoc = Literal["oficio", "memorando", "despacho", "nota_empenho", "portaria", "requerimento"]


class Documento(BaseModel):
    tipo: TipoDoc = Field(description="Espécie do documento administrativo.")
    numero: str = Field(description="Número do documento no formato NNN/AAAA, sem siglas do setor; "
                                    "para nota de empenho, o código completo (ex.: 2026NE000123).")
    data: str = Field(description="Data de emissão no formato AAAA-MM-DD.")
    valor: Optional[float] = Field(description="Valor monetário principal em reais, como número; "
                                               "null se o documento não mencionar valor.")
    interessado: str = Field(description="Pessoa física ou jurídica cujo direito ou obrigação é tratado "
                                         "(requerente, credor, contratada, autor da ação, notificado).")
    prazo_dias: Optional[int] = Field(description="Prazo para resposta ou cumprimento, em dias; "
                                                  "null se não houver prazo.")


CAMPOS = list(Documento.model_fields)

INSTRUCAO = (
    "Você é um assistente do setor de protocolo de um órgão público estadual. "
    "Extraia do documento os campos: tipo (oficio, memorando, despacho, nota_empenho, "
    "portaria ou requerimento), numero (NNN/AAAA, sem siglas do setor; para nota de empenho "
    "o código completo), data (AAAA-MM-DD), valor (número em reais ou null se ausente), "
    "interessado (pessoa física ou jurídica cujo direito ou obrigação é tratado) e "
    "prazo_dias (inteiro em dias ou null se ausente). Valores e prazos escritos por extenso "
    "devem ser convertidos para número. Não invente informações."
)

# Usado apenas pelo caminho do parser de texto, que não declara esquema à API.
INSTRUCAO_JSON = INSTRUCAO + (
    " Responda somente com um objeto JSON com exatamente as chaves "
    "tipo, numero, data, valor, interessado e prazo_dias."
)
