"""Base inteiramente fictícia: regras didáticas, sem validade jurídica."""
import json
import unicodedata
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
from typing import Annotated
from langchain_core.tools import tool, StructuredTool
from pydantic import BaseModel, Field, ConfigDict

REGRAS = {
    "certidao": {"servico": "certidão", "prazo_dias": 10, "taxa_base": "100.00", "fonte": "Manual fictício PROT-01"},
    "recurso": {"servico": "recurso", "prazo_dias": 15, "taxa_base": "200.00", "fonte": "Manual fictício PROT-02"},
    "copia": {"servico": "cópia", "prazo_dias": 5, "taxa_base": "20.00", "fonte": "Manual fictício PROT-03"},
}
def sem_acento(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))

@tool
def consultar_regra(servico: Annotated[str, Field(description="Serviço: certidão, recurso ou cópia")]) -> str:
    """Consulta prazo e taxa no manual FICTÍCIO do protocolo. Use para regras locais;
    não use para conceitos gerais. Não invente regras para serviços ausentes."""
    chave = sem_acento(servico)
    regra = next((v for k,v in REGRAS.items() if k in chave), None)
    return json.dumps(regra or {"erro": "Serviço não encontrado na base fictícia"}, ensure_ascii=False)

def calcular_data(data_inicio: Annotated[str, Field(description="Data inicial ISO AAAA-MM-DD")],
                  dias: Annotated[int, Field(ge=0, le=3650, description="Quantidade de dias corridos; exclui o dia inicial")]) -> str:
    """Calcula vencimento em dias CORRIDOS, excluindo o dia inicial, sem feriados.
    Use com data e prazo explícitos ou prazo retornado pelo manual fictício."""
    return (date.fromisoformat(data_inicio) + timedelta(days=dias)).isoformat()

class Taxa(BaseModel):
    model_config = ConfigDict(extra="forbid")
    valor_base: Decimal = Field(gt=0, le=1000000, description="Taxa principal em reais, explicitamente informada ou retornada pelo manual")
    meses_atraso: int = Field(ge=0, le=120, description="Número inteiro de meses de atraso explicitamente informado pelo usuário")
    aplicar_multa: bool = Field(default=True, description="Se aplica multa única de 2%; padrão verdadeiro")

def _taxa(valor_base: Decimal, meses_atraso: int, aplicar_multa: bool = True) -> str:
    valor_base = Decimal(str(valor_base))
    total = valor_base * (1 + Decimal("0.01") * meses_atraso + (Decimal("0.02") if aplicar_multa else 0))
    return json.dumps({"total_reais": str(total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)),
                       "regra": "Simulação: juros simples de 1%/mês e multa única de 2% sobre o principal"}, ensure_ascii=False)

calcular_taxa = StructuredTool.from_function(func=_taxa, name="calcular_taxa",
    description="Simula taxa com juros simples de 1% ao mês e multa única de 2%. Não use quando o principal ou os meses de atraso não tiverem origem explícita; peça os dados ausentes. Nunca autoriza cobrança ou quitação.",
    args_schema=Taxa)
# Segunda forma: função Python normal convertida apenas ao montar a lista.
FERRAMENTAS = [consultar_regra, StructuredTool.from_function(calcular_data), calcular_taxa]

if __name__ == "__main__":
    from langchain_core.utils.function_calling import convert_to_openai_tool
    print(json.dumps([convert_to_openai_tool(t) for t in FERRAMENTAS], ensure_ascii=False, indent=2))
