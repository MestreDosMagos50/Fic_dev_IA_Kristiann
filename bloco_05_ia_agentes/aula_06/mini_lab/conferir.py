"""Conta faltas apontadas/omitidas após o servidor preencher a planilha.

python conferir.py resultados/RODADA/conferencia_minutas.csv
Preencha as duas colunas com sim ou nao e anote a evidência observada.
"""
import argparse
import csv
import json


def resumir(linhas):
    resumo = {"faltas_confirmadas": 0, "agente_apontou": 0, "agente_deixou_passar": 0,
              "pendentes": 0, "nao_confirmadas_pelo_servidor": 0}
    for linha in linhas:
        humano, agente = linha["conferencia_servidor"].lower(), linha["agente_apontou"].lower()
        if humano not in {"sim", "nao"} or agente not in {"sim", "nao"}:
            resumo["pendentes"] += 1
        elif humano == "nao":
            resumo["nao_confirmadas_pelo_servidor"] += 1
        else:
            resumo["faltas_confirmadas"] += 1
            resumo["agente_apontou" if agente == "sim" else "agente_deixou_passar"] += 1
    return resumo


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("planilha")
    args = parser.parse_args()
    with open(args.planilha, encoding="utf-8-sig", newline="") as arquivo:
        print(json.dumps(resumir(list(csv.DictReader(arquivo))), ensure_ascii=False, indent=2))
