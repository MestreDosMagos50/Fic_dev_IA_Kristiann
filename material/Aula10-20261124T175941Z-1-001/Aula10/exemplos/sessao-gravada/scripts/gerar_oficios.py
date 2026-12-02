#!/usr/bin/env python3
"""Gera ofícios de pendência a partir do cadastro e das inconsistências do mês."""

import argparse
import csv
import calendar
from datetime import date, datetime, timedelta
from pathlib import Path


RAIZ = Path(__file__).resolve().parent.parent
ENTRADA = RAIZ / "dados" / "entrada"
CADASTRO = RAIZ / "dados" / "unidades.csv"
MODELO = RAIZ / "modelos" / "oficio_pendencia.md"

MESES = [
    "janeiro", "fevereiro", "março", "abril", "maio", "junho",
    "julho", "agosto", "setembro", "outubro", "novembro", "dezembro",
]


def ler_unidades():
    with CADASTRO.open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo, delimiter=";"))


def ler_inconsistencias(caminho):
    if not caminho.exists():
        return {}
    por_unidade = {}
    with caminho.open(encoding="utf-8-sig", newline="") as arquivo:
        for registro in csv.DictReader(arquivo, delimiter=";"):
            por_unidade.setdefault(registro["unidade"], []).append(registro)
    return por_unidade


def arquivos_da_unidade(unidade):
    codigo = unidade["codigo"].lower()
    return sorted(
        caminho.name
        for caminho in ENTRADA.iterdir()
        if caminho.is_file() and caminho.suffix.lower() in {".csv", ".xlsx"}
        and codigo in caminho.stem.lower()
    )


def pascoa(ano):
    """Calcula a data da Páscoa pelo algoritmo gregoriano de Meeus/Jones/Butcher."""
    a = ano % 19
    b = ano // 100
    c = ano % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return date(ano, mes, dia)


def feriados_nacionais(ano):
    pascoa_data = pascoa(ano)
    return {
        date(ano, 1, 1), date(ano, 4, 21), date(ano, 5, 1),
        date(ano, 9, 7), date(ano, 10, 12), date(ano, 11, 2),
        date(ano, 11, 15), date(ano, 11, 20), date(ano, 12, 25),
        pascoa_data - timedelta(days=2),
    }


def adicionar_dias_uteis(data_inicial, quantidade):
    feriados = feriados_nacionais(data_inicial.year)
    data = data_inicial
    adicionados = 0
    while adicionados < quantidade:
        data += timedelta(days=1)
        if data.weekday() < 5 and data not in feriados:
            adicionados += 1
    return data


def data_por_extenso(data):
    return f"{data.day} de {MESES[data.month - 1]} de {data.year}"


def pendencias_da_unidade(unidade, inconsistencias):
    pendencias = []
    arquivos = arquivos_da_unidade(unidade)
    if not arquivos:
        pendencias.append("A planilha de frequência não foi enviada.")
    for registro in inconsistencias.get(unidade["unidade"], []):
        pendencias.append(
            f"O arquivo {registro['arquivo']}, linha {registro['linha']}, apresenta: {registro['motivo']}."
        )
    return pendencias


def principal():
    parser = argparse.ArgumentParser(description="Gera ofícios de pendência da frequência.")
    parser.add_argument("mes", help="mês de referência no formato AAAA-MM")
    parser.add_argument("--numero-inicial", type=int, required=True, help="primeiro número de ofício")
    argumentos = parser.parse_args()
    try:
        referencia = datetime.strptime(argumentos.mes, "%Y-%m")
    except ValueError as erro:
        raise SystemExit("O mês deve estar no formato AAAA-MM.") from erro
    if argumentos.numero_inicial < 1:
        raise SystemExit("O número inicial deve ser positivo.")

    hoje = date.today()
    prazo = adicionar_dias_uteis(hoje, 5)
    caminho_inconsistencias = RAIZ / "saida" / f"inconsistencias_{argumentos.mes}.csv"
    inconsistencias = ler_inconsistencias(caminho_inconsistencias)
    modelo = MODELO.read_text(encoding="utf-8")
    diretorio_saida = RAIZ / "saida" / "oficios"
    diretorio_saida.mkdir(parents=True, exist_ok=True)

    numero = argumentos.numero_inicial
    gerados = []
    for unidade in ler_unidades():
        pendencias = pendencias_da_unidade(unidade, inconsistencias)
        if not pendencias:
            continue
        texto_pendencias = "\n".join(f"- {pendencia}" for pendencia in pendencias)
        substituicoes = {
            "numero": numero,
            "ano": hoje.year,
            "data_extenso": data_por_extenso(hoje),
            "responsavel": unidade["responsavel"],
            "unidade": unidade["unidade"],
            "mes_extenso": f"{MESES[referencia.month - 1]} de {referencia.year}",
            "pendencias": texto_pendencias,
            "prazo": data_por_extenso(prazo),
        }
        oficio = modelo
        for marcador, valor in substituicoes.items():
            oficio = oficio.replace("{" + marcador + "}", str(valor))
        destino = diretorio_saida / f"oficio_{unidade['codigo']}.md"
        destino.write_text(oficio, encoding="utf-8")
        gerados.append(destino)
        numero += 1

    print(f"Ofícios gerados: {len(gerados)}")
    for destino in gerados:
        print(destino.relative_to(RAIZ))


if __name__ == "__main__":
    principal()
