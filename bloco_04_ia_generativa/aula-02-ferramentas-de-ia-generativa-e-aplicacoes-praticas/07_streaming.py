import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN"),
)

stream = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[
        {"role": "user", "content": "Explique o que é inteligência artificial em 3 frases."}
    ],
    max_tokens=300,
    stream=True,
)

for pedaco in stream:
    if not pedaco.choices:
        continue
    conteudo = pedaco.choices[0].delta.content
    if conteudo:
        print(conteudo, end="", flush=True)
print()
