import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN"),
)

mensagens = [
    {
        "role": "system",
        "content": "Você é um assistente especializado em administração pública brasileira.",
    },
]

def conversar(texto_usuario: str) -> str:
    mensagens.append({"role": "user", "content": texto_usuario})

    resposta = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=mensagens,
        max_tokens=500,
    )

    texto_resposta = resposta.choices[0].message.content
    mensagens.append({"role": "assistant", "content": texto_resposta})
    return texto_resposta

print(conversar("O que é um edital de licitação?"))
print(conversar("Quais são as modalidades mais comuns?"))
print(conversar("Resuma o que conversamos até agora."))
