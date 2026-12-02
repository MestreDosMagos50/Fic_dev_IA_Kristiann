"""Configuração da aula 06. Nunca copia nem imprime a chave da aula 02."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
REPOSITORIO = BASE.parents[2]
ENV_ANTERIOR = REPOSITORIO / "bloco_05_ia_agentes/aula_02/mini_lab/.env"
load_dotenv(BASE / ".env", override=False)
load_dotenv(ENV_ANTERIOR, override=False)
os.environ["AGNO_TELEMETRY"] = "false"
os.environ["OTEL_SDK_DISABLED"] = "true"
os.environ["CREWAI_TELEMETRY_ENABLED"] = "false"
os.environ["CREWAI_TRACING_ENABLED"] = "false"

MODELO = os.getenv("MODELO_AULA06", "gpt-5.6-luna")
# Referência do material, não uma cotação atual nem valor faturado.
# Ao trocar de modelo, informe ambas as tarifas para calcular a estimativa.
PRECO_ENTRADA = os.getenv("PRECO_ENTRADA_USD_MILHAO")
PRECO_SAIDA = os.getenv("PRECO_SAIDA_USD_MILHAO")
if PRECO_ENTRADA is None and PRECO_SAIDA is None and MODELO == "gpt-5.6-luna":
    PRECO_ENTRADA, PRECO_SAIDA = "0.20", "1.20"
    ORIGEM_TARIFA = "referência didática do PDF da aula 06"
else:
    ORIGEM_TARIFA = "configuração local; conferir com o provedor"


def estimar_custo(entrada, saida):
    if None in (entrada, saida, PRECO_ENTRADA, PRECO_SAIDA):
        return None
    return round((entrada * float(PRECO_ENTRADA) + saida * float(PRECO_SAIDA)) / 1e6, 8)


def modelo(paralelas=False, identificador=None, cliente=None):
    from agno.models.openai import OpenAIChat

    return OpenAIChat(
        id=identificador or MODELO,
        reasoning_effort="none",
        request_params={"parallel_tool_calls": paralelas},
        timeout=30,
        max_retries=0,
        **({"client": cliente} if cliente is not None else {}),
    )
