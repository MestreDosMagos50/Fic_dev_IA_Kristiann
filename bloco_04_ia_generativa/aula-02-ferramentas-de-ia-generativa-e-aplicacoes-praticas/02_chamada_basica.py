import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

# O roteador da Hugging Face fala o mesmo "idioma" da API da OpenAI.
# Muda apenas o base_url e a chave usada.
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN"),
)

resposta = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {"role": "user", "content": "Qual é a capital do Brasil? Responda em uma frase."}
    ],
    max_tokens=200,
)

print(resposta.choices[0].message.content)
