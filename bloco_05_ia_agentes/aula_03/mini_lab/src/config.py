"""Credenciais reaproveitadas sem copiar nem imprimir a chave."""
import os
from pathlib import Path
from dotenv import load_dotenv
RAIZ = Path(__file__).resolve().parents[1]
load_dotenv(RAIZ / ".env")
load_dotenv(RAIZ.parent.parent / "aula_02" / "mini_lab" / ".env")
RESULTADOS = RAIZ / "resultados"
# US$/milhão: entrada, entrada em cache, saída. Fontes no README.
PRECOS = {"gpt-5-nano": (0.05, 0.005, 0.40),
          "gpt-5.6-luna": (0.20, 0.02, 1.20),
          "gpt-5.6-terra": (2.00, 0.20, 12.00)}
CONFIGURACOES = [
    {"nome": "nano", "modelo": "gpt-5-nano", "esforco": "minimal"},
    {"nome": "luna", "modelo": "gpt-5.6-luna", "esforco": "none"},
    {"nome": "terra", "modelo": "gpt-5.6-terra", "esforco": "none"},
]
VOLUME = int(os.getenv("VOLUME_MENSAL", "5000"))

def custo(modelo, entrada, cache, saida):
    a, b, c = PRECOS[modelo]
    return ((entrada-cache)*a + cache*b + saida*c)/1_000_000
