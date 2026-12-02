# ============================================================
# Aula 12 – Agentes e Subagentes no OpenCode
# Módulo: Agentes Autônomos | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 01: Cálculo do vencimento de prazos administrativos
# Seção 2.3 – Projeto da Assessoria Técnica
# Requisitos: nenhum (biblioteca padrão do Python 3.10 ou superior)
# ============================================================
"""Calcula o vencimento de um prazo contado a partir do recebimento.

A contagem exclui o dia do começo e inclui o do vencimento, como manda o
art. 66 da Lei nº 9.784/1999. Em dias corridos, um vencimento que cai em fim
de semana ou feriado passa ao primeiro dia útil seguinte (art. 66, § 1º); em
dias úteis, só entram na conta os dias de expediente. Os feriados vêm de
calendario/feriados-2026.txt.

Uso: python3 ferramentas/prazo.py 2026-10-02 10 uteis
"""
import json
import pathlib
import sys
from datetime import date, timedelta

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ARQ_FERIADOS = RAIZ / "calendario" / "feriados-2026.txt"


def feriados() -> set[date]:
    datas = set()
    for linha in ARQ_FERIADOS.read_text(encoding="utf-8").splitlines():
        linha = linha.strip()
        if linha and not linha.startswith("#"):
            datas.add(date.fromisoformat(linha.split()[0]))
    return datas


def dia_util(d: date, fer: set[date]) -> bool:
    return d.weekday() < 5 and d not in fer


def vencimento(inicio: date, dias: int, tipo: str, fer: set[date]) -> date:
    d = inicio
    if tipo == "corridos":
        d = inicio + timedelta(days=dias)
        while not dia_util(d, fer):
            d += timedelta(days=1)
        return d
    contados = 0
    while contados < dias:
        d += timedelta(days=1)
        if dia_util(d, fer):
            contados += 1
    return d


def main() -> None:
    if len(sys.argv) != 4 or sys.argv[3] not in ("corridos", "uteis"):
        sys.exit("uso: python3 ferramentas/prazo.py AAAA-MM-DD DIAS corridos|uteis")
    inicio = date.fromisoformat(sys.argv[1])
    dias, tipo = int(sys.argv[2]), sys.argv[3]
    fer = feriados()
    fim = vencimento(inicio, dias, tipo, fer)
    hoje = date.today()
    print(json.dumps({
        "recebido_em": inicio.strftime("%d/%m/%Y"),
        "prazo": f"{dias} dias {'úteis' if tipo == 'uteis' else 'corridos'}",
        "vencimento": fim.strftime("%d/%m/%Y"),
        "dias_restantes": (fim - hoje).days,
        "referencia": hoje.strftime("%d/%m/%Y"),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
