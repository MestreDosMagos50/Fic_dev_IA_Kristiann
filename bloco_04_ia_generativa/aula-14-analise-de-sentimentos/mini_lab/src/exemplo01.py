# ============================================================
# Aula 14 – Análise de Sentimentos
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 01: A falha — pedir estatística ao modelo em vez de contar
# Seção 2 – O Modelo Não Conta, Ele Estima
# Requisitos: pip install openai pandas python-dotenv
# ============================================================
#
# Este programa faz de propósito o que a aula recomenda NÃO fazer:
# entrega as 70 manifestações ao modelo de uma vez e pede que ele
# devolva os números agregados. Em seguida compara cada resposta com
# a contagem exata feita em Python sobre o mesmo arquivo.
#
# Uso:
#   python src/exemplo01.py            # esforço de raciocínio "none"
#   python src/exemplo01.py medium     # repete com raciocínio ativado

import json
import os
import sys
from collections import Counter

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
MINI_LAB_DIR = os.path.dirname(SRC_DIR)
for p in [os.path.join(MINI_LAB_DIR, ".env"), os.path.join(SRC_DIR, ".env"), ".env"]:
    if os.path.exists(p):
        load_dotenv(p)
        break

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MODELO = "gpt-5.6-luna"
EXECUCOES = 3
ESFORCO = sys.argv[1] if len(sys.argv) > 1 else "none"

DADOS_DIR = os.path.join(MINI_LAB_DIR, "dados")
RESULTADOS_DIR = os.path.join(MINI_LAB_DIR, "resultados")
os.makedirs(RESULTADOS_DIR, exist_ok=True)

CORPUS = os.path.join(DADOS_DIR, "manifestacoes_sinteticas.csv")
if not os.path.exists(CORPUS):
    CORPUS = os.path.join(SRC_DIR, "manifestacoes_sinteticas.csv")

GABARITO = os.path.join(DADOS_DIR, "gabarito_manual.csv")
if not os.path.exists(GABARITO):
    GABARITO = os.path.join(SRC_DIR, "gabarito_manual.csv")

SAIDA = os.path.join(RESULTADOS_DIR, f"estimativas_lote_{ESFORCO}.json")

CLASSES = ["positivo", "negativo", "neutro", "misto"]


def montar_prompt(df: pd.DataFrame) -> str:
    """Monta o pedido em lote: todas as manifestações em uma única chamada."""
    linhas = [
        f"[{r.id}] ({r.data} | {r.orgao}) {r.texto}"
        for r in df.itertuples()
    ]
    return f"""Abaixo estão todas as manifestações recebidas pela Ouvidoria no período.

{chr(10).join(linhas)}

Analise o conjunto e responda em JSON, com estes campos exatos:

{{
  "total_manifestacoes": número inteiro de manifestações na lista,
  "manifestacoes_em_marco": quantas têm data em março de 2026,
  "por_orgao": {{ "nome do órgão": quantidade, ... }},
  "por_sentimento": {{ "positivo": n, "negativo": n, "neutro": n, "misto": n }},
  "percentual_negativas": percentual de manifestações negativas, com uma casa decimal
}}"""


def perguntar_em_lote(prompt: str) -> tuple[dict, int, int]:
    kwargs = {
        "model": MODELO,
        "messages": [{"role": "user", "content": prompt}],
        "response_format": {"type": "json_object"},
        "max_completion_tokens": 4000,
    }
    if ESFORCO != "none":
        kwargs["reasoning_effort"] = ESFORCO

    resposta = client.chat.completions.create(**kwargs)
    bruto = resposta.choices[0].message.content
    dados = json.loads(bruto)
    return dados, resposta.usage.prompt_tokens, resposta.usage.completion_tokens


def contar_em_python(df: pd.DataFrame, gab: pd.DataFrame) -> dict:
    """A verdade: contagem exata, feita pelo código, sobre o mesmo arquivo."""
    return {
        "total_manifestacoes": len(df),
        "manifestacoes_em_marco": int(df["data"].str.startswith("2026-03").sum()),
        "por_orgao": dict(Counter(df["orgao"])),
        "por_sentimento": {c: int((gab["sentimento"] == c).sum()) for c in CLASSES},
        "percentual_negativas": round(
            100 * (gab["sentimento"] == "negativo").sum() / len(gab), 1
        ),
    }


def imprimir_tabela(verdade: dict, execucoes: list[dict]) -> None:
    print(f"\n{'Indicador':<26} {'Valor correto':<14} " +
          " ".join(f"Execução {i+1:<3}" for i in range(len(execucoes))))
    print("-" * 68)

    def linha(rotulo, valor_real, chave):
        valores = [str(e.get(chave, "—")) for e in execucoes]
        print(f"{rotulo:<26} {str(valor_real):<14} " +
              " ".join(f"{v:<12}" for v in valores))

    linha("Total de manifestações", verdade["total_manifestacoes"], "total_manifestacoes")
    linha("Manifestações em março", verdade["manifestacoes_em_marco"], "manifestacoes_em_marco")

    neg_real = verdade["por_sentimento"]["negativo"]
    negs = [str(e.get("por_sentimento", {}).get("negativo", "—")) for e in execucoes]
    print(f"{'Negativas':<26} {neg_real:<14} " + " ".join(f"{v:<12}" for v in negs))

    pct_real = f"{verdade['percentual_negativas']}%"
    pcts = [f"{e.get('percentual_negativas', '—')}%" for e in execucoes]
    print(f"{'Percentual de negativas':<26} {pct_real:<14} " + " ".join(f"{v:<12}" for v in pcts))

    somas = [str(sum(e.get("por_orgao", {}).values())) if "por_orgao" in e else "—"
             for e in execucoes]
    print(f"{'Soma das contagens/órgão':<26} {len(pd.read_csv(CORPUS)):<14} " +
          " ".join(f"{s:<12}" for s in somas))

    print("\nContagem por órgão — correto vs estimado na 1ª execução:")
    primeira = execucoes[0].get("por_orgao", {})
    todos_orgaos = sorted(set(verdade["por_orgao"]) | set(primeira))
    for o in todos_orgaos:
        real = verdade["por_orgao"].get(o, 0)
        est = primeira.get(o, "—")
        delta = f"({est - real:+d})" if isinstance(est, int) else ""
        print(f"  {o:<32} real: {real:>2}   modelo: {str(est):>2} {delta}")


def main():
    df = pd.read_csv(CORPUS)
    gab = pd.read_csv(GABARITO)
    prompt = montar_prompt(df)

    print(f"Modelo: {MODELO}  |  esforço de raciocínio: {ESFORCO}")
    print(f"Enviando {len(df)} manifestações em um único prompt ({len(prompt)} caracteres)...")

    verdade = contar_em_python(df, gab)
    execucoes = []

    for i in range(1, EXECUCOES + 1):
        print(f"Execução {i} de {EXECUCOES}...", end="", flush=True)
        dados, entrada, saida = perguntar_em_lote(prompt)
        execucoes.append(dados)
        print(f" ok ({saida} tokens de saída)")

    with open(SAIDA, "w", encoding="utf-8") as f:
        json.dump({"verdade": verdade, "execucoes": execucoes}, f, ensure_ascii=False, indent=2)

    imprimir_tabela(verdade, execucoes)
    print(f"\nRespostas gravadas em {SAIDA}")


if __name__ == "__main__":
    main()
