"""Configuração local; a chave da aula 02 nunca é copiada ou registrada."""
import os
from pathlib import Path

from dotenv import load_dotenv

BASE = Path(__file__).resolve().parent
load_dotenv(BASE / '.env', override=False)
load_dotenv(BASE.parents[1] / 'aula_02/mini_lab/.env', override=False)
os.environ['AGNO_TELEMETRY'] = 'false'
os.environ['OTEL_SDK_DISABLED'] = 'true'

MODELO = os.getenv('MODELO_AULA07', 'gpt-5.6-luna')
_entrada = os.getenv('PRECO_ENTRADA_USD_MILHAO')
_saida = os.getenv('PRECO_SAIDA_USD_MILHAO')
REFERENCIA_DIDATICA = _entrada is None and _saida is None and MODELO == 'gpt-5.6-luna'
PRECO_ENTRADA = float(_entrada) if _entrada is not None else (0.20 if REFERENCIA_DIDATICA else None)
PRECO_SAIDA = float(_saida) if _saida is not None else (1.20 if REFERENCIA_DIDATICA else None)


def custo(entrada, saida):
    if None in (entrada, saida, PRECO_ENTRADA, PRECO_SAIDA):
        return None
    return (entrada * PRECO_ENTRADA + saida * PRECO_SAIDA) / 1_000_000
