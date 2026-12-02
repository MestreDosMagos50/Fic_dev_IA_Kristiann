# ============================================================
# Aula 14 – Análise de Sentimentos
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 05: A incerteza do classificador
# Seção 4 – Concordância, casos limítrofes e acurácia medida
# Requisitos: pip install openai pandas python-dotenv
# ============================================================

import os
import sys
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
from dotenv import load_dotenv
from openai import BadRequestError, OpenAI, RateLimitError

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
MINI_LAB_DIR = os.path.dirname(SRC_DIR)
for p in [os.path.join(MINI_LAB_DIR, ".env"), os.path.join(SRC_DIR, ".env"), ".env"]:
    if os.path.exists(p):
        load_dotenv(p)
        break

from exemplo02 import Classificacao, INSTRUCAO

DADOS_DIR = os.path.join(MINI_LAB_DIR, "dados")
RESULTADOS_DIR = os.path.join(MINI_LAB_DIR, "resultados")

CORPUS = os.path.join(DADOS_DIR, "manifestacoes_sinteticas.csv")
if not os.path.exists(CORPUS):
    CORPUS = os.path.join(SRC_DIR, "manifestacoes_sinteticas.csv")

GABARITO = os.path.join(DADOS_DIR, "gabarito_manual.csv")
if not os.path.exists(GABARITO):
    GABARITO = os.path.join(SRC_DIR, "gabarito_manual.csv")

ROTULOS = os.path.join(RESULTADOS_DIR, "rotulos.csv")
if not os.path.exists(ROTULOS):
    ROTULOS = os.path.join(SRC_DIR, "rotulos.csv")

MODELO_OPENAI = "gpt-5.6-luna"
MODELO_ABERTO = "openai/gpt-oss-20b"        # servido pela Groq
ESFORCO = "low"                             # o mesmo do exemplo02.py
EXECUCOES = int(sys.argv[1]) if len(sys.argv) > 1 else 3

PARALELAS_OPENAI = 6
PAUSA_GROQ = 10.0                           # segundos entre chamadas
RECORTE_SEGUNDA_OPINIAO = 20                # manifestações comparadas na Parte C

openai_client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
groq_api_key = os.getenv("GROQ_API_KEY")
groq_client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=groq_api_key or "vazio",
) if groq_api_key else None


def classificar_com(cliente: OpenAI, modelo: str, texto: str, tentativas: int = 6) -> str:
    """Devolve apenas o sentimento, que é o rótulo em análise aqui."""
    kwargs = {
        "model": modelo,
        "messages": [
            {"role": "system", "content": INSTRUCAO},
            {"role": "user", "content": f"MANIFESTAÇÃO:\n{texto}"},
        ],
        "response_format": Classificacao,
        "max_completion_tokens": 4000,
    }
    if not modelo.startswith("openai/"):
        kwargs["reasoning_effort"] = ESFORCO

    for tentativa in range(1, tentativas + 1):
        try:
            resposta = cliente.chat.completions.parse(**kwargs)
            return resposta.choices[0].message.parsed.sentimento
        except RateLimitError:
            if tentativa == tentativas:
                raise
            espera = 15 * tentativa
            print(f"[429 limite de taxa no {modelo}: aguardando {espera}s]",
                  file=sys.stderr, flush=True)
            time.sleep(espera)
        except BadRequestError as erro:
            if "reasoning_effort" in str(erro) and "reasoning_effort" in kwargs:
                del kwargs["reasoning_effort"]
                continue
            raise


def rodada_paralela(textos: list[str]) -> list[str]:
    """Classifica a lista inteira disparando várias chamadas ao mesmo tempo."""
    with ThreadPoolExecutor(max_workers=PARALELAS_OPENAI) as executor:
        futuros = [
            executor.submit(classificar_com, openai_client, MODELO_OPENAI, t)
            for t in textos
        ]
        return [f.result() for f in futuros]


def main():
    df = pd.read_csv(CORPUS)
    gab = pd.read_csv(GABARITO)
    junto = df.merge(gab, on="id", suffixes=("", "_gab"))
    n = len(junto)

    print("=" * 70)
    print("A. Acurácia contra rótulos manuais (sem chamada de API)")
    print("=" * 70)

    if not os.path.exists(ROTULOS):
        print(f"Arquivo {ROTULOS} não encontrado. Execute o exemplo02.py antes.")
        return

    rot = pd.read_csv(ROTULOS)
    conferencia = rot.merge(gab, on="id", suffixes=("_modelo", "_gab"))
    acertos = (conferencia["sentimento_modelo"] == conferencia["sentimento_gab"]).sum()
    print(f"Rótulos gravados: {len(conferencia)}  |  acertos: {acertos} "
          f"({100 * acertos / len(conferencia):.1f}%)")

    divergencias = conferencia[conferencia["sentimento_modelo"] != conferencia["sentimento_gab"]]
    if not divergencias.empty:
        print("Divergências encontradas:")
        for r in divergencias.itertuples():
            amb = " (marcado como ambíguo)" if r.ambiguo else ""
            print(f"  {r.id}: gabarito={r.sentimento_gab:<8} modelo={r.sentimento_modelo}{amb}")

    print("\n" + "=" * 70)
    print(f"B. Estabilidade entre {EXECUCOES} execuções do mesmo modelo ({MODELO_OPENAI})")
    print(f"   {n} manifestações x {EXECUCOES} rodadas = {n * EXECUCOES} chamadas")
    print("=" * 70)

    rodadas = []
    textos = junto["texto"].tolist()
    inicio = time.perf_counter()

    for i in range(1, EXECUCOES + 1):
        print(f"Rodada {i} de {EXECUCOES}...", end="", flush=True)
        t0 = time.perf_counter()
        rotulos_rodada = rodada_paralela(textos)
        rodadas.append(rotulos_rodada)
        print(f" ok ({time.perf_counter() - t0:.1f} s)")

    total_s = time.perf_counter() - inicio
    print(f"\nTempo total da Parte B: {total_s:.1f} s")

    por_item = list(zip(*rodadas))
    concordancias = sum(len(set(r)) == 1 for r in por_item)
    pct = 100 * concordancias / n

    print(f"\nManifestações com rótulo idêntico nas {EXECUCOES} rodadas: "
          f"{concordancias} de {n} ({pct:.1f}%)")

    oscilaram = [
        (junto.iloc[i].id, junto.iloc[i].ambiguo, Counter(r))
        for i, r in enumerate(por_item)
        if len(set(r)) > 1
    ]

    if oscilaram:
        print(f"\nManifestações que oscilaram ({len(oscilaram)}):")
        for ident, ambiguo, contagem in oscilaram:
            marca = " (marcado como ambíguo pelo revisor)" if ambiguo else ""
            divisao = ", ".join(f"{k}: {v}" for k, v in contagem.items())
            print(f"  {ident}: {divisao}{marca}")
    else:
        print("Nenhuma manifestação oscilou entre as rodadas.")

    print("\nEvolução do total de negativas por rodada:")
    for i, r in enumerate(rodadas, 1):
        negs = sum(s == "negativo" for s in r)
        print(f"  Rodada {i}: {negs} negativas ({100 * negs / n:.1f}%)")

    print("\n" + "=" * 70)
    print("C. Concordância com segundo classificador (Groq)")
    print("=" * 70)

    if not groq_client or not groq_api_key:
        print("GROQ_API_KEY não configurada no .env. Parte C ignorada.")
        return

    print("Executando Parte C...")


if __name__ == "__main__":
    main()
