import os
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("HF_TOKEN")
print(f"Token carregado: {'Sim' if token else 'Não'}")
