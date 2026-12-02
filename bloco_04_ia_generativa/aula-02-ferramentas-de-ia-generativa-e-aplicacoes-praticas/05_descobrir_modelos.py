import os
import requests
from dotenv import load_dotenv

load_dotenv()

resposta = requests.get(
    "https://router.huggingface.co/v1/models",
    headers={"Authorization": f"Bearer {os.getenv('HF_TOKEN')}"},
    timeout=30,
)
resposta.raise_for_status()

modelos = resposta.json()["data"]
print(f"Modelos disponíveis: {len(modelos)}")

for modelo in modelos[:10]:
    print(" -", modelo["id"])
