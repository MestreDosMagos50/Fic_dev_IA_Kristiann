"""Empacota as medições para abrir o painel por arquivo local."""
from pathlib import Path
import csv
import json
import sqlite3

base = Path(__file__).resolve().parents[1]
dados = {k: json.loads((base / "resultados" / (k + ".json")).read_text()) for k in ("minilab", "exemplos", "verificacoes")}
material = base / "../../material/aula16-20261202T181501Z-1-001/aula16/exemplos"
dados["fluxos"], dados["cartas"] = {}, {}
for grupo in ("minilab", "exemplos"):
    dados["fluxos"][grupo] = []
    for f in sorted((base / "workflows" / grupo).glob("*.json")):
        w = json.loads(f.read_text())
        dados["fluxos"][grupo].append({"nome": w["name"], "id": w["id"], "arquivo": str(f.relative_to(base)),
            "nos":[{"nome": n["name"], "tipo": n["type"].split(".")[-1], "off": bool(n.get("disabled"))} for n in w["nodes"]],
            "ligacoes":[[origem, lig["node"], tipo] for origem, saidas in w["connections"].items()
                        for tipo, portas in saidas.items() for porta in portas for lig in porta]})
    docs = (base if grupo == "minilab" else material) / "documentos"
    dados["cartas"][grupo] = {f.name:f.read_text() for f in sorted(docs.glob("servico-*.md"))}
with sqlite3.connect(f"file:{base}/.instancia/.n8n/database.sqlite?mode=ro", uri=True) as db:
    dados["tabelas"] = {nome:f"http://localhost:5687/projects/{proj}/datatables/{tid}"
                        for tid,nome,proj in db.execute("SELECT id,name,projectId FROM data_table")}
(base / "interface/dados.js").write_text("window.AULA16 = " + json.dumps(dados, ensure_ascii=False) + ";\n")

with (base / "resultados/conferencia.csv").open("w", encoding="utf-8-sig", newline="") as arquivo:
    tabela = csv.writer(arquivo, delimiter=";")
    tabela.writerow(["Projeto", "Cenário", "Mensagem", "Resposta", "Ferramentas", "Fonte ou critério",
                     "Resposta correta?", "Desvio encontrado", "Tokens de API", "Tempo (s)", "Execução n8n"])
    for grupo in ("minilab", "exemplos"):
        for r in dados[grupo]:
            tabela.writerow([grupo, r["cenario"], r["mensagem"], r["resposta"], ", ".join(r["ferramentas"]),
                             r["fonte"], "Sim" if r["correta"] else "Revisar", r["desvio"], r["tokens"],
                             str(r["segundos"]).replace(".", ","), r["execucao"]])
