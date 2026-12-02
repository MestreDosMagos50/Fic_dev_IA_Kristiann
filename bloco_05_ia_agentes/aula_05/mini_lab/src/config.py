"""Configuração local; a chave é reutilizada sem ser copiada ou impressa."""
import os
from pathlib import Path
from dotenv import load_dotenv
from compat import configurar_asyncio

COMPAT_ASYNC = configurar_asyncio()

BASE = Path(__file__).resolve().parents[1]
load_dotenv(BASE / '.env')
load_dotenv(BASE.parents[1] / 'aula_02/mini_lab/.env')
os.environ['OTEL_SDK_DISABLED'] = 'true'
os.environ['CREWAI_TELEMETRY_ENABLED'] = 'false'
os.environ['CREWAI_TRACING_ENABLED'] = 'false'
MODELO = os.getenv('MODELO_AULA05', 'gpt-5.6-luna')

def modelo():
    from crewai import LLM
    return LLM(model='openai/' + MODELO, temperature=1, reasoning_effort='none',
               max_completion_tokens=1800, timeout=90, max_retries=0)
