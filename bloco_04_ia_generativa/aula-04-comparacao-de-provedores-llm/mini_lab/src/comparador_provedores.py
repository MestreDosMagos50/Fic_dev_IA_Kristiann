"""
Mini LAB - Comparador de Provedores de LLM
Parte 2: Desenvolvimento

Este script compara destinos de inferência (provedores diretos e roteadores)
medindo:
1. Latência individual de cada chamada (cronometrada em segundos)
2. Tokens consumidos (prompt e completion via response.usage)
3. Custo estimado em dólares (US$/chamada) com base na tabela de preços do provedor
4. Tratamento robusto com try/except para que destinos indisponíveis ou sem créditos
   não interrompam a bateria de testes.
5. Gravação estruturada dos resultados em arquivo de texto.
"""

import os
import sys
import time
from datetime import datetime
from typing import List, Dict, Any
from dotenv import load_dotenv
from openai import OpenAI

# Adiciona o diretório atual ao path para importar a tabela de preços
sys.path.insert(0, os.path.dirname(__file__))
from tabela_precos import calcular_custo_chamada, TABELA_PRECOS

# Carrega variáveis de ambiente
load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

# ==============================================================================
# PERGUNTAS DE TESTE OFICIAIS DO ENUNCIADO
# ==============================================================================
PERGUNTAS_TESTE = [
    {
        "id": 1,
        "titulo": "Normativo / Jurídico",
        "prompt": "O que é a Lei 14.133/2021 e qual norma ela substituiu?",
    },
    {
        "id": 2,
        "titulo": "Comunicação Oficial",
        "prompt": "Redija um e-mail formal solicitando informações sobre o andamento de um processo administrativo.",
    },
    {
        "id": 3,
        "titulo": "Cálculo e Raciocínio",
        "prompt": "Um contrato de R$ 100.000,00 recebe reajuste de 5%. Qual é o novo valor?",
    },
]

# ==============================================================================
# DESTINOS CONFIGURADOS PARA COMPARAÇÃO
# Cada destino especifica endpoint, chave de API, modelo e chave da tabela de preços
# ==============================================================================
DESTINOS = [
    {
        "identificador": "groq_llama3_8b",
        "nome": "Groq (Llama 3.1 8B Instant)",
        "base_url": "https://api.groq.com/openai/v1",
        "env_var": "GROQ_API_KEY",
        "modelo": "llama-3.1-8b-instant",
        "chave_preco": "groq_llama3_8b",
        "tipo": "Provedor Direto (LPU)",
    },
    {
        "identificador": "openai_gpt4o_mini",
        "nome": "OpenAI (GPT-4o Mini)",
        "base_url": "https://api.openai.com/v1",
        "env_var": "OPENAI_API_KEY",
        "modelo": "gpt-4o-mini",
        "chave_preco": "openai_gpt4o_mini",
        "tipo": "Provedor Direto (Proprietário)",
    },
    {
        "identificador": "hf_cheapest",
        "nome": "Hugging Face Router (:cheapest)",
        "base_url": "https://router.huggingface.co/v1",
        "env_var": "HF_TOKEN",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:cheapest",
        "chave_preco": "hf_cheapest",
        "tipo": "Roteador Inteligente",
    },
    {
        "identificador": "hf_novita",
        "nome": "Hugging Face Router (Backend Novita)",
        "base_url": "https://router.huggingface.co/v1",
        "env_var": "HF_TOKEN",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:novita",
        "chave_preco": "hf_novita",
        "tipo": "Roteador (Destino Fixo)",
    },
    {
        "identificador": "hf_deepinfra",
        "nome": "Hugging Face Router (Backend DeepInfra)",
        "base_url": "https://router.huggingface.co/v1",
        "env_var": "HF_TOKEN",
        "modelo": "meta-llama/Llama-3.1-8B-Instruct:deepinfra",
        "chave_preco": "hf_deepinfra",
        "tipo": "Roteador (Destino Fixo)",
    },
]


def testar_destino_com_perguntas(destino: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Executa a bateria de três perguntas para um destino específico.
    Utiliza try/except para proteger contra falhas de conexão, limites de crédito,
    ausência de credenciais ou timeouts, garantindo que o loop prossiga.
    """
    nome_destino = destino["nome"]
    chave_api = os.getenv(destino["env_var"])
    resultados_destino = []

    print(f"\n{'='*75}")
    print(f"Iniciando bateria para destino: {nome_destino}")
    print(f"Tipo: {destino['tipo']} | Modelo: {destino['modelo']}")
    print(f"{'='*75}")

    if not chave_api:
        print(f"[PULADO/CONFIGURAÇÃO] Variável {destino['env_var']} não informada no .env.")
        for p in PERGUNTAS_TESTE:
            resultados_destino.append({
                "destino": nome_destino,
                "pergunta_id": p["id"],
                "pergunta_texto": p["prompt"],
                "sucesso": False,
                "tempo_s": 0.0,
                "tokens_prompt": 0,
                "tokens_saida": 0,
                "custo_usd": 0.0,
                "erro": f"Chave {destino['env_var']} ausente no arquivo .env",
                "resposta": "",
            })
        return resultados_destino

    try:
        client = OpenAI(
            base_url=destino["base_url"],
            api_key=chave_api,
            timeout=40.0,
        )
    except Exception as e:
        print(f"[ERRO AO CRIAR CLIENTE] {e}")
        for p in PERGUNTAS_TESTE:
            resultados_destino.append({
                "destino": nome_destino,
                "pergunta_id": p["id"],
                "pergunta_texto": p["prompt"],
                "sucesso": False,
                "tempo_s": 0.0,
                "tokens_prompt": 0,
                "tokens_saida": 0,
                "custo_usd": 0.0,
                "erro": f"Falha ao instanciar cliente: {str(e)}",
                "resposta": "",
            })
        return resultados_destino

    for p in PERGUNTAS_TESTE:
        pergunta_texto = p["prompt"]
        print(f" -> Pergunta #{p['id']}: \"{pergunta_texto[:45]}...\"")

        inicio = time.perf_counter()
        try:
            chamada = client.chat.completions.create(
                model=destino["modelo"],
                messages=[{"role": "user", "content": pergunta_texto}],
                temperature=0.2,
                max_tokens=400,
            )
            fim = time.perf_counter()
            latencia = fim - inicio

            conteudo = chamada.choices[0].message.content or ""
            usage = chamada.usage
            tokens_in = getattr(usage, "prompt_tokens", 0) if usage else 0
            tokens_out = getattr(usage, "completion_tokens", 0) if usage else 0

            custo = calcular_custo_chamada(
                destino["chave_preco"],
                tokens_in,
                tokens_out,
            )

            print(f"    [SUCESSO] Tempo: {latencia:.2f}s | Saída: {tokens_out} tokens | Custo: US$ {custo:.6f}")

            resultados_destino.append({
                "destino": nome_destino,
                "pergunta_id": p["id"],
                "pergunta_texto": pergunta_texto,
                "sucesso": True,
                "tempo_s": round(latencia, 2),
                "tokens_prompt": tokens_in,
                "tokens_saida": tokens_out,
                "custo_usd": custo,
                "erro": None,
                "resposta": conteudo.strip(),
            })

        except Exception as falha:
            fim = time.perf_counter()
            latencia = fim - inicio
            msg_erro = str(falha)
            # Simplifica mensagens comuns para exibição
            resumo_erro = msg_erro
            if "402" in msg_erro or "no remaining credits" in msg_erro:
                resumo_erro = "HTTP 402 - Sem créditos pré-pagos disponíveis no provedor"
            elif "401" in msg_erro or "invalid_api_key" in msg_erro:
                resumo_erro = "HTTP 401 - Chave de API inválida ou não autorizada"
            elif "429" in msg_erro or "rate limit" in msg_erro.lower():
                resumo_erro = "HTTP 429 - Limite de taxa (Rate Limit) atingido"

            print(f"    [FALHA TRATADA] Tempo: {latencia:.2f}s | Erro: {resumo_erro}")

            resultados_destino.append({
                "destino": nome_destino,
                "pergunta_id": p["id"],
                "pergunta_texto": pergunta_texto,
                "sucesso": False,
                "tempo_s": round(latencia, 2),
                "tokens_prompt": 0,
                "tokens_saida": 0,
                "custo_usd": 0.0,
                "erro": resumo_erro,
                "resposta": "",
            })

    return resultados_destino


def salvar_relatorio_arquivo(
    todos_resultados: List[Dict[str, Any]],
    caminho_arquivo: str,
):
    """Grava os resultados em arquivo de texto formatado."""
    os.makedirs(os.path.dirname(caminho_arquivo), exist_ok=True)
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    with open(caminho_arquivo, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("MINI LAB — COMPARAÇÃO DE PROVEDORES DE LLM (LATÊNCIA, CUSTO E QUALIDADE)\n")
        f.write(f"Data e Hora da Execução: {agora}\n")
        f.write("=" * 80 + "\n\n")

        for r in todos_resultados:
            status = "SUCESSO" if r["sucesso"] else "FALHA TRATADA"
            f.write(f"Destino:     {r['destino']}\n")
            f.write(f"Pergunta #{r['pergunta_id']}: {r['pergunta_texto']}\n")
            f.write(f"Status:      {status}\n")
            f.write(f"Tempo:       {r['tempo_s']:.2f} s\n")
            f.write(f"Tokens In:   {r['tokens_prompt']}\n")
            f.write(f"Tokens Out:  {r['tokens_saida']}\n")
            f.write(f"Custo Est.:  US$ {r['custo_usd']:.6f}\n")
            if r["sucesso"]:
                f.write(f"Resposta:\n{r['resposta']}\n")
            else:
                f.write(f"Detalhes do Erro:\n{r['erro']}\n")
            f.write("-" * 80 + "\n\n")

        # Tabela consolidada ao final do arquivo
        f.write("QUADRO SÍNTESE DE EXECUÇÃO:\n")
        f.write(f"{'Destino':<32} | {'P#':<2} | {'Tempo (s)':<9} | {'Tokens Out':<10} | {'US$/chamada':<12} | {'Status':<10}\n")
        f.write("-" * 85 + "\n")
        for r in todos_resultados:
            status_txt = "OK" if r["sucesso"] else "FALHA"
            f.write(f"{r['destino'][:32]:<32} | {r['pergunta_id']:<2} | {r['tempo_s']:<9.2f} | {r['tokens_saida']:<10} | US$ {r['custo_usd']:<8.6f} | {status_txt:<10}\n")
        f.write("\n" + "=" * 80 + "\n")


def main():
    print("================================================================================")
    print("Mini LAB — Comparador de Provedores de LLM")
    print("Medindo Latência, Custo e Qualidade em Português")
    print("================================================================================")

    todos_resultados = []
    for d in DESTINOS:
        res = testar_destino_com_perguntas(d)
        todos_resultados.extend(res)

    caminho_saida = os.path.join(
        os.path.dirname(__file__),
        "..",
        "resultados",
        "resultados_execucao.txt",
    )
    salvar_relatorio_arquivo(todos_resultados, caminho_saida)

    print(f"\n{'='*75}")
    print(f"Execução concluída com sucesso!")
    print(f"Relatório detalhado gravado em: {caminho_saida}")
    print(f"{'='*75}\n")


if __name__ == "__main__":
    main()
