import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN"),
)

resposta = client.chat.completions.create(
    model="openai/gpt-oss-20b",
    messages=[{"role": "user", "content": "Qual é a capital do Brasil?"}],
    max_tokens=200,
)

mensagem = resposta.choices[0].message
print("Resposta: ", mensagem.content)
print("Raciocínio:", (mensagem.model_extra or {}).get("reasoning"))
print("Tokens de raciocínio:", resposta.usage.completion_tokens_details.reasoning_tokens)
