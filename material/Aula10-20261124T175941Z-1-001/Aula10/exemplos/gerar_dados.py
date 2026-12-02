# ============================================================
# Aula 10 – Ambiente de Desenvolvimento com Agentes: OpenCode
# Módulo: Agentes Autônomos | Curso: Formação em IA – UNEMAT/RISC
# Exemplo 01: Gerador do acervo fictício de frequência do setor
# Seção 8.1 – Acervo de frequência
# Requisitos: uv run --with openpyxl python3 gerar_dados.py
# ============================================================
"""Gera, dentro de `setor-frequencia/dados/`, as planilhas de frequência de
setembro de 2026 enviadas por quatro unidades regionais fictícias, além do
cadastro das unidades.

Cada unidade exporta a planilha de um jeito, como acontece na prática: há
arquivo separado por ponto e vírgula e por vírgula, data no formato brasileiro
e no formato ISO, códigos de situação e situações por extenso, uma planilha do
Excel e um arquivo gravado na codificação do Windows. A quinta unidade não
enviou a planilha. Há também três defeitos plantados de propósito: uma linha
duplicada, uma linha sem matrícula e um registro com data fora do mês.

Todos os nomes e matrículas são fictícios, sorteados com semente fixa, e não
correspondem a pessoas reais.
"""
import csv
import datetime as dt
import pathlib
import random

from openpyxl import Workbook

AQUI = pathlib.Path(__file__).resolve().parent
DADOS = AQUI / "setor-frequencia" / "dados"
ENTRADA = DADOS / "entrada"

ANO, MES = 2026, 9
FERIADOS = {dt.date(2026, 9, 7)}   # Independência do Brasil
DIAS_UTEIS = [d for d in (dt.date(ANO, MES, i) for i in range(1, 31))
              if d.weekday() < 5 and d not in FERIADOS]

PRENOMES = ["Ana", "Bruno", "Carla", "Daniel", "Elaine", "Fábio", "Gisele", "Hugo",
            "Isabela", "João", "Karina", "Luís", "Márcia", "Nelson", "Olívia", "Paulo",
            "Quésia", "Rafael", "Sílvia", "Tiago", "Úrsula", "Vítor", "Wanda", "Yara"]
SOBRENOMES = ["Almeida", "Barbosa", "Cardoso", "Duarte", "Esteves", "Ferraz", "Gomes",
              "Henriques", "Lacerda", "Macedo", "Nogueira", "Pacheco", "Queiroz",
              "Rezende", "Siqueira", "Teixeira", "Vasconcelos", "Xavier"]

# Situação sorteada para cada dia útil: presença na maior parte dos dias.
SITUACOES = ["P"] * 90 + ["F"] * 4 + ["FJ"] * 3 + ["AT"] * 3
POR_EXTENSO = {"P": "presente", "F": "falta", "FJ": "falta justificada", "AT": "atestado"}

UNIDADES = [
    # (código, nome, responsável, e-mail, enviou?)
    ("cuiaba", "Unidade Regional de Cuiabá", "Marta Ferraz Lacerda", "ur.cuiaba@exemplo.org", True),
    ("rondonopolis", "Unidade Regional de Rondonópolis", "Gilberto Nogueira Duarte", "ur.rondonopolis@exemplo.org", True),
    ("sinop", "Unidade Regional de Sinop", "Helena Pacheco Rezende", "ur.sinop@exemplo.org", True),
    ("caceres", "Unidade Regional de Cáceres", "Otávio Siqueira Macedo", "ur.caceres@exemplo.org", True),
    ("barra_do_garcas", "Unidade Regional de Barra do Garças", "Lúcia Xavier Esteves", "ur.barradogarcas@exemplo.org", False),
]


def servidores(sorteio: random.Random, base: int, n: int = 6) -> list[tuple[str, str]]:
    """Sorteia n servidores fictícios com matrícula sequencial a partir de base."""
    vistos, lista = set(), []
    while len(lista) < n:
        nome = f"{sorteio.choice(PRENOMES)} {sorteio.choice(SOBRENOMES)} {sorteio.choice(SOBRENOMES)}"
        if nome not in vistos:
            vistos.add(nome)
            lista.append((str(base + len(lista) * 7), nome))
    return lista


def registros(sorteio: random.Random, equipe: list[tuple[str, str]], faltoso: int) -> list[list]:
    """Uma linha por servidor e dia útil; o servidor de índice `faltoso` acumula faltas."""
    linhas = []
    for i, (matricula, nome) in enumerate(equipe):
        for dia in DIAS_UTEIS:
            situacao = sorteio.choice(SITUACOES)
            if i == faltoso and dia.day in (9, 15, 22, 28):
                situacao = "F"
            linhas.append([matricula, nome, dia, situacao])
    return linhas


def main() -> None:
    sorteio = random.Random(2026)
    ENTRADA.mkdir(parents=True, exist_ok=True)

    # Cuiabá: ponto e vírgula, UTF-8, data dd/mm/aaaa, códigos.
    equipe = servidores(sorteio, 201100)
    with open(ENTRADA / "frequencia_cuiaba_2026-09.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["matricula", "nome", "data", "situacao"])
        for m, n, d, s in registros(sorteio, equipe, faltoso=2):
            w.writerow([m, n, d.strftime("%d/%m/%Y"), s])

    # Rondonópolis: vírgula, UTF-8, data ISO, situação por extenso, cabeçalho acentuado.
    equipe = servidores(sorteio, 305200)
    with open(ENTRADA / "frequencia_rondonopolis_2026-09.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=",")
        w.writerow(["Matrícula", "Servidor", "Dia", "Registro"])
        for m, n, d, s in registros(sorteio, equipe, faltoso=4):
            w.writerow([m, n, d.isoformat(), POR_EXTENSO[s]])

    # Sinop: planilha do Excel, cabeçalho em maiúsculas, coluna extra e uma linha duplicada.
    equipe = servidores(sorteio, 410300)
    wb = Workbook()
    ws = wb.active
    ws.title = "Setembro"
    ws.append(["MATRICULA", "NOME", "LOTACAO", "DATA", "SITUACAO"])
    linhas = registros(sorteio, equipe, faltoso=-1)
    for m, n, d, s in linhas:
        ws.append([int(m), n.upper(), "UR SINOP", d.strftime("%d/%m/%Y"), s])
    m, n, d, s = linhas[30]
    ws.append([int(m), n.upper(), "UR SINOP", d.strftime("%d/%m/%Y"), s])   # duplicada
    wb.save(ENTRADA / "FREQ_SINOP_SET2026.xlsx")

    # Cáceres: ponto e vírgula, codificação do Windows (cp1252), linha sem matrícula e data fora do mês.
    equipe = servidores(sorteio, 520400)
    linhas = registros(sorteio, equipe, faltoso=1)
    with open(ENTRADA / "frequencia_caceres_2026-09.csv", "w", newline="", encoding="cp1252") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["matricula", "nome", "data", "situacao"])
        for i, (m, n, d, s) in enumerate(linhas):
            if i == 12:
                m = ""                       # matrícula em branco
            if i == 40:
                d = dt.date(2026, 10, 1)     # data fora do mês de referência
            w.writerow([m, n, d.strftime("%d/%m/%Y"), s])

    # Cadastro das unidades, com o responsável que recebe o ofício.
    with open(DADOS / "unidades.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["codigo", "unidade", "responsavel", "email"])
        for codigo, nome, resp, email, _ in UNIDADES:
            w.writerow([codigo, nome, resp, email])

    print(f"{len(DIAS_UTEIS)} dias úteis em {MES:02d}/{ANO}")
    for arq in sorted(ENTRADA.iterdir()):
        print(f"  {arq.name}")


if __name__ == "__main__":
    main()
