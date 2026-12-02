import os
import time
from dotenv import load_dotenv
from openai import OpenAI

# Carrega as variáveis de ambiente (HF_TOKEN)
load_dotenv()

# Verifica se o token foi carregado
if not os.getenv("HF_TOKEN"):
    print("ERRO: O arquivo .env não foi encontrado ou o HF_TOKEN não foi configurado.")
    print("Crie um arquivo .env com o conteúdo: HF_TOKEN=hf_seu_token_aqui")
    exit(1)

client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=os.getenv("HF_TOKEN"),
)

# Pergunta sugerida
pergunta = "Explique, em até 3 frases e em linguagem acessível a um cidadão, o que é um pregão eletrônico."

# 3 modelos escolhidos para comparação
modelos = [
    "meta-llama/Llama-3.1-8B-Instruct",
    "Qwen/Qwen3-4B-Instruct-2507",
    "google/gemma-3-4b-it"
]

resultados = []

print(f"Iniciando a comparação de modelos...\nPergunta: {pergunta}\n")

for modelo in modelos:
    print(f"Testando modelo: {modelo}")
    inicio = time.time()
    
    try:
        resposta = client.chat.completions.create(
            model=modelo,
            messages=[{"role": "user", "content": pergunta}],
            max_tokens=300,
        )
        
        fim = time.time()
        tempo_decorrido = fim - inicio
        tokens_saida = resposta.usage.completion_tokens
        texto_resposta = resposta.choices[0].message.content
        
        resultado = (
            f"Modelo: {modelo}\n"
            f"Tempo: {tempo_decorrido:.2f}s\n"
            f"Tokens de saída: {tokens_saida}\n"
            f"Resposta:\n{texto_resposta}\n"
            f"{'-'*50}\n"
        )
        resultados.append(resultado)
        print(f"Sucesso! ({tempo_decorrido:.2f}s)\n")
        
    except Exception as e:
        fim = time.time()
        tempo_decorrido = fim - inicio
        erro = f"Modelo: {modelo}\nTempo: {tempo_decorrido:.2f}s\nErro: {str(e)}\n{'-'*50}\n"
        resultados.append(erro)
        print(f"Falha! ({tempo_decorrido:.2f}s) - {str(e)}\n")

# Salvar os resultados em um arquivo de texto
arquivo_saida = "resultados.txt"
with open(arquivo_saida, "w", encoding="utf-8") as f:
    f.write(f"PERGUNTA: {pergunta}\n\n")
    f.writelines(resultados)

print(f"Comparação finalizada! Resultados salvos em {arquivo_saida}")
