import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN"),
)

# max_tokens pequeno demais: o raciocínio consome tudo
resposta = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[{"role": "user", "content": "Qual é a capital do Brasil?"}],
    max_tokens=20,
)
print(resposta.choices[0].message.content) # imprime '' — string vazia!
