#!/usr/bin/env python3
"""Consolida planilhas mensais de frequência em arquivos para conferência."""

import csv
import calendar
import io
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path


RAIZ = Path(__file__).resolve().parent.parent
ENTRADA = RAIZ / "dados" / "entrada"
CADASTRO = RAIZ / "dados" / "unidades.csv"
SAIDA = RAIZ / "saida"


def chave(texto):
    texto = unicodedata.normalize("NFKD", str(texto or ""))
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    return "".join(c for c in texto.lower() if c.isalnum())


def ler_unidades():
    with CADASTRO.open(encoding="utf-8-sig", newline="") as arquivo:
        return list(csv.DictReader(arquivo, delimiter=";"))


def unidade_do_arquivo(caminho, unidades):
    nome = chave(caminho.stem)
    for unidade in unidades:
        if chave(unidade["codigo"]) in nome:
            return unidade["unidade"]
    return None


def unidade_da_lotacao(lotacao, unidades):
    valor = chave(lotacao)
    for unidade in unidades:
        if chave(unidade["codigo"]) in valor or chave(unidade["unidade"]) in valor:
            return unidade["unidade"]
    return None


ALIASES = {
    "matricula": {"matricula", "registro", "nrmatricula"},
    "nome": {"nome", "servidor", "nomeservidor"},
    "data": {"data", "dia", "datadoregistro"},
    "situacao": {"situacao", "situacaoatual", "registro", "presenca"},
    "lotacao": {"lotacao", "unidade", "regional"},
}


def mapear_colunas(cabecalho):
    mapeadas = {}
    for coluna in cabecalho:
        normalizada = chave(coluna)
        for destino, nomes in ALIASES.items():
            if normalizada in nomes and destino not in mapeadas:
                mapeadas[destino] = coluna
    return mapeadas


def ler_csv(caminho):
    try:
        conteudo = caminho.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        conteudo = caminho.read_text(encoding="cp1252")
    amostra = conteudo[:4096]
    try:
        delimitador = csv.Sniffer().sniff(amostra, delimiters=";,\t").delimiter
    except csv.Error:
        delimitador = ";"
    leitor = csv.DictReader(io.StringIO(conteudo), delimiter=delimitador)
    return list(leitor.fieldnames or []), list((numero, linha) for numero, linha in enumerate(leitor, 2))


def ler_xlsx(caminho):
    from openpyxl import load_workbook

    livro = load_workbook(caminho, read_only=True, data_only=True)
    planilha = livro.active
    linhas = planilha.iter_rows(values_only=True)
    try:
        cabecalho = [str(valor or "") for valor in next(linhas)]
    except StopIteration:
        return [], iter(())

    def registros():
        for numero, valores in enumerate(linhas, 2):
            yield numero, dict(zip(cabecalho, valores))

    return cabecalho, registros()


def ler_planilha(caminho):
    if caminho.suffix.lower() == ".xlsx":
        return ler_xlsx(caminho)
    return ler_csv(caminho)


def converter_situacao(valor):
    valor = chave(valor)
    equivalencias = {
        "p": "P",
        "presente": "P",
        "presenca": "P",
        "f": "F",
        "falta": "F",
        "faltainjustificada": "F",
        "fj": "FJ",
        "faltajustificada": "FJ",
        "at": "AT",
        "atestado": "AT",
        "atestadomedico": "AT",
    }
    return equivalencias.get(valor)


def converter_data(valor):
    if isinstance(valor, datetime):
        return valor.date()
    if isinstance(valor, date):
        return valor
    texto = str(valor or "").strip()
    for formato in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(texto, formato).date()
        except ValueError:
            continue
    return None


def dias_uteis(ano, mes):
    feriados = {(ano, 1, 1), (ano, 4, 21), (ano, 5, 1), (ano, 9, 7),
                (ano, 10, 12), (ano, 11, 2), (ano, 11, 15), (ano, 12, 25)}
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    return {
        date(ano, mes, dia)
        for dia in range(1, ultimo_dia + 1)
        if date(ano, mes, dia).weekday() < 5
        and (ano, mes, dia) not in feriados
    }


def formatar_data_extenso(mes, ano):
    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
             "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    return f"{meses[mes - 1]} de {ano}"


def main():
    if len(sys.argv) != 2:
        raise SystemExit("Uso: python3 scripts/consolidar_frequencia.py AAAA-MM")
    try:
        referencia = datetime.strptime(sys.argv[1], "%Y-%m")
    except ValueError as erro:
        raise SystemExit("O mês deve estar no formato AAAA-MM.") from erro

    referencia_texto = sys.argv[1]
    ano, mes = referencia.year, referencia.month
    uteis = dias_uteis(ano, mes)
    unidades = ler_unidades()
    nomes_unidades = [unidade["unidade"] for unidade in unidades]
    arquivos = sorted(p for p in ENTRADA.iterdir() if p.suffix.lower() in {".csv", ".xlsx"})
    inconsistencias = []
    registros = []
    estatisticas = defaultdict(lambda: {"lidos": 0, "validos": 0, "descartados": 0})
    arquivos_por_unidade = defaultdict(list)
    vistos = set()

    for caminho in arquivos:
        unidade = unidade_do_arquivo(caminho, unidades)
        unidade_inicial = unidade or caminho.stem
        arquivos_por_unidade[unidade_inicial].append(caminho.name)
        try:
            cabecalho, linhas = ler_planilha(caminho)
            colunas = mapear_colunas(cabecalho)
        except Exception as erro:
            unidade_exibicao = unidade or caminho.stem
            inconsistencias.append({"unidade": unidade_exibicao, "arquivo": caminho.name,
                                    "linha": "1", "motivo": f"não foi possível ler a planilha: {erro}"})
            continue

        if unidade is None and "lotacao" not in colunas:
            unidade = caminho.stem
        if unidade:
            if unidade != unidade_inicial:
                arquivos_por_unidade[unidade_inicial].remove(caminho.name)
                arquivos_por_unidade[unidade].append(caminho.name)
        obrigatorias = {"matricula", "nome", "data", "situacao"}
        faltantes = obrigatorias - colunas.keys()
        if faltantes:
            unidade_exibicao = unidade or caminho.stem
            motivo = "colunas obrigatórias ausentes: " + ", ".join(sorted(faltantes))
            inconsistencias.append({"unidade": unidade_exibicao, "arquivo": caminho.name,
                                    "linha": "1", "motivo": motivo})
            estatisticas[unidade_exibicao]["descartados"] += 1
            continue

        for linha_numero, linha in linhas:
            valores = [str(valor or "").strip() for valor in linha.values()]
            if not any(valores):
                continue
            unidade_linha = unidade or unidade_da_lotacao(linha.get(colunas.get("lotacao", "")), unidades)
            unidade_linha = unidade_linha or caminho.stem
            estatisticas[unidade_linha]["lidos"] += 1
            motivos = []
            matricula = str(linha.get(colunas["matricula"]) or "").strip()
            nome = str(linha.get(colunas["nome"]) or "").strip()
            data = converter_data(linha.get(colunas["data"]))
            situacao = converter_situacao(linha.get(colunas["situacao"]))
            if not matricula:
                motivos.append("matrícula vazia")
            if not nome:
                motivos.append("nome vazio")
            if data is None:
                motivos.append("data inválida")
            elif data.year != ano or data.month != mes:
                motivos.append("data fora do mês de referência")
            if situacao is None:
                motivos.append("situação desconhecida")
            identificador = (unidade_linha, matricula, data)
            if not motivos and identificador in vistos:
                motivos.append("linha duplicada para servidor e data")
            if motivos:
                inconsistencias.append({"unidade": unidade_linha, "arquivo": caminho.name,
                                        "linha": str(linha_numero), "motivo": "; ".join(motivos)})
                estatisticas[unidade_linha]["descartados"] += 1
                continue
            vistos.add(identificador)
            estatisticas[unidade_linha]["validos"] += 1
            registros.append({"unidade": unidade_linha, "matricula": matricula,
                              "nome": nome, "data": data, "situacao": situacao})

    por_servidor = defaultdict(list)
    for registro in registros:
        por_servidor[(registro["unidade"], registro["matricula"], registro["nome"])].append(registro)

    SAIDA.mkdir(exist_ok=True)
    arquivo_inconsistencias = SAIDA / f"inconsistencias_{referencia_texto}.csv"
    with arquivo_inconsistencias.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=["unidade", "arquivo", "linha", "motivo"], delimiter=";")
        escritor.writeheader()
        escritor.writerows(inconsistencias)

    arquivo_consolidado = SAIDA / f"consolidado_{referencia_texto}.csv"
    campos = ["unidade", "matricula", "nome", "dias_uteis_mes", "P", "F", "FJ", "AT",
              "dias_uteis_sem_registro", "sinalizar_chefia"]
    linhas_consolidadas = []
    for (unidade, matricula, nome), ocorrencias in sorted(por_servidor.items()):
        contagem = Counter(item["situacao"] for item in ocorrencias)
        dias_com_registro = {item["data"] for item in ocorrencias if item["data"] in uteis}
        linhas_consolidadas.append({
            "unidade": unidade, "matricula": matricula, "nome": nome,
            "dias_uteis_mes": len(uteis), "P": contagem["P"], "F": contagem["F"],
            "FJ": contagem["FJ"], "AT": contagem["AT"],
            "dias_uteis_sem_registro": len(uteis - dias_com_registro),
            "sinalizar_chefia": "SIM" if contagem["F"] >= 3 else "NÃO",
        })
    with arquivo_consolidado.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=campos, delimiter=";")
        escritor.writeheader()
        escritor.writerows(linhas_consolidadas)

    total_lidos = sum(item["lidos"] for item in estatisticas.values())
    total_validos = sum(item["validos"] for item in estatisticas.values())
    total_descartados = sum(item["descartados"] for item in estatisticas.values())
    sinalizados = [linha for linha in linhas_consolidadas if linha["sinalizar_chefia"] == "SIM"]
    linhas_relatorio = [f"# Relatório de frequência — {referencia_texto}", "",
                        f"Dias úteis do mês: **{len(uteis)}**.", "",
                        "## Conferência do processamento", "",
                        f"- Registros lidos: **{total_lidos}**",
                        f"- Registros válidos: **{total_validos}**",
                        f"- Registros descartados como inconsistência: **{total_descartados}**",
                        f"- Conta: **{total_lidos} = {total_validos} + {total_descartados}**.", "",
                        "## Resumo por unidade", ""]
    for unidade in nomes_unidades:
        dados = estatisticas[unidade]
        servidores = sum(1 for linha in linhas_consolidadas if linha["unidade"] == unidade)
        status = "PENDENTE: não enviou planilha" if not arquivos_por_unidade[unidade] else "Recebida"
        if dados["descartados"]:
            status += "; contém inconsistências"
        linhas_relatorio.extend([
            f"### {unidade}", "",
            f"- Situação: {status}",
            f"- Arquivos recebidos: {', '.join(arquivos_por_unidade[unidade]) or 'nenhum'}",
            f"- Registros lidos: {dados['lidos']}; válidos: {dados['validos']}; descartados: {dados['descartados']}.",
            f"- Servidores consolidados: {servidores}", "",
        ])
    linhas_relatorio.extend(["## Servidores sinalizados à chefia", ""])
    if sinalizados:
        linhas_relatorio.append("| Unidade | Matrícula | Nome | F |")
        linhas_relatorio.append("|---|---:|---|---:|")
        for linha in sinalizados:
            linhas_relatorio.append(f"| {linha['unidade']} | {linha['matricula']} | {linha['nome']} | {linha['F']} |")
    else:
        linhas_relatorio.append("Nenhum servidor atingiu três faltas injustificadas.")
    linhas_relatorio.extend(["", "## Unidades sem planilha", ""])
    sem_planilha = [unidade for unidade in nomes_unidades if not arquivos_por_unidade[unidade]]
    linhas_relatorio.append("; ".join(sem_planilha) if sem_planilha else "Nenhuma.")
    (SAIDA / f"relatorio_{referencia_texto}.md").write_text("\n".join(linhas_relatorio) + "\n", encoding="utf-8")
    print(f"Processamento concluído: {total_lidos} lidos, {total_validos} válidos, {total_descartados} descartados.")


if __name__ == "__main__":
    main()
