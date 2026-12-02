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
import argparse
import json
import pathlib
import sys
from datetime import date, timedelta

RAIZ = pathlib.Path(__file__).resolve().parent.parent
ARQ_FERIADOS = RAIZ / "calendario" / "feriados-2026.txt"


def referencia() -> date:
    """Data da simulação didática, independente do relógio da máquina."""
    return date.fromisoformat((RAIZ / "calendario/referencia.txt").read_text().strip())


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
    if isinstance(dias, bool) or not isinstance(dias, int) or not 1 <= dias <= 3660:
        raise ValueError("dias deve estar entre 1 e 3660")
    if tipo not in ("corridos", "uteis"):
        raise ValueError("tipo deve ser corridos ou uteis")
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


def situacao(dias_restantes: int) -> str:
    if dias_restantes < 0:
        return "VENCIDO"
    if dias_restantes <= 5:
        return "URGENTE"
    if dias_restantes <= 10:
        return "ATENÇÃO"
    return "NO PRAZO"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inicio", type=date.fromisoformat)
    parser.add_argument("dias", type=int)
    parser.add_argument("tipo", choices=("corridos", "uteis"))
    parser.add_argument("--referencia", type=date.fromisoformat, default=referencia())
    args = parser.parse_args()
    inicio, dias, tipo = args.inicio, args.dias, args.tipo
    fer = feriados()
    try:
        fim = vencimento(inicio, dias, tipo, fer)
    except ValueError as erro:
        parser.error(str(erro))
    hoje = args.referencia
    print(json.dumps({
        "recebido_em": inicio.strftime("%d/%m/%Y"),
        "prazo": f"{dias} dias {'úteis' if tipo == 'uteis' else 'corridos'}",
        "vencimento": fim.strftime("%d/%m/%Y"),
        "dias_restantes": (fim - hoje).days,
        "referencia": hoje.strftime("%d/%m/%Y"),
        "situacao": situacao((fim - hoje).days),
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
