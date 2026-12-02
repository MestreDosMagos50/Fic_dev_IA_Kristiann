"""Configuração sem cópia nem exposição das credenciais."""
import os
from pathlib import Path
from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parents[1]
load_dotenv(RAIZ / ".env")
load_dotenv(RAIZ.parents[1] / "aula_02" / "mini_lab" / ".env")
os.environ["OTEL_SDK_DISABLED"] = "true"
os.environ["CREWAI_TELEMETRY_ENABLED"] = "false"
os.environ["CREWAI_TRACING_ENABLED"] = "false"
MODELO = os.getenv("MODELO_ANALISE", "gpt-5.6-luna")
JUIZ = os.getenv("MODELO_JUIZ", "gpt-5.6-terra")
# Estimativa pelas tarifas de referência do curso/aula 03, NÃO valor faturado.
# A página pública atual não exibe estes modelos antigos. Não extrapolar para outros.
PRECOS = {"gpt-5.6-luna": (0.20, 0.02, 1.20),
          "gpt-5.6-terra": (2.00, 0.20, 12.00)}
def custo(modelo, entrada, cache, saida):
    if modelo not in PRECOS:
        return None
    a, b, c = PRECOS[modelo]
    return ((entrada-cache)*a + cache*b + saida*c)/1_000_000
