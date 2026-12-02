"""Prepara os arquivos da instância exclusiva da aula usando os exemplos originais."""
import argparse
import ast
import csv
import json
import shutil
from pathlib import Path
from uuid import NAMESPACE_DNS, uuid5

AULA = Path(__file__).resolve().parents[1]
FONTE = AULA.parents[1] / "material/aula15-20261201T175905Z-1-001/aula15/exemplos"
ARQUIVOS = AULA / ".arquivos"
MES = "2026-09"
IDS = ["aula15Mensal0001", "aula15Semanal002", "aula15Backup0003"]
FERIADOS = ["2026-01-01", "2026-04-03", "2026-04-21", "2026-05-01", "2026-09-07",
            "2026-10-12", "2026-11-02", "2026-11-20", "2026-12-25"]


def gravar(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n")


def no(w, nome):
    return next(n for n in w["nodes"] if n["name"] == nome)


def novo(nome, tipo, versao, posicao, parametros):
    return dict(id=str(uuid5(NAMESPACE_DNS, "aula15/" + nome)), name=nome,
                type="n8n-nodes-base." + tipo, typeVersion=versao, position=posicao, parameters=parametros)


def ligar(w, origem, destino):
    w["connections"][origem] = {"main": [[{"node": destino, "type": "main", "index": 0}]]}


RESUMO = """const c = $input.first().json;
const unidades = c.por_unidade;
const faltantes = unidades.filter(u => !u.registros_lidos).map(u => u.unidade);
const revisar = unidades.filter(u => u.registros_descartados).map(u => u.unidade);
const sinalizados = unidades.reduce((s, u) => s + u.servidores_sinalizados, 0);
const texto = [
  `Em ${c.mes_ref}, a conferência de ${c.dias_uteis} dias úteis contabilizou ${c.conferencia.lidos} registros, dos quais ${c.conferencia.validos} válidos e ${c.conferencia.descartados} descartados.`,
  faltantes.length ? `Aguardamos a planilha de: ${faltantes.join(', ')}.` : 'Todas as unidades enviaram a planilha.',
  revisar.length ? `Há inconsistências em: ${revisar.join(', ')}.` : 'Todas as linhas recebidas passaram pela conferência.',
  `A regra de três ou mais faltas injustificadas sinalizou ${sinalizados} servidores à chefia.`
].join(' ');
return [{json: {texto}}];"""


def preparar(pasta_fluxos, usar_ia=False, modelo="gpt-4.1-mini"):
    pasta_fluxos.mkdir(parents=True, exist_ok=True)
    destino = ARQUIVOS / "frequencia"
    destino.mkdir(exist_ok=True, parents=True)
    for p in (FONTE / "frequencia").rglob("*"):
        alvo = destino / p.relative_to(FONTE / "frequencia")
        if p.is_file() and not alvo.exists():
            alvo.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, alvo)
    for pasta in [destino / MES / "barra_do_garcas", destino / "relatorios", ARQUIVOS / "backup"]:
        pasta.mkdir(parents=True, exist_ok=True)
    # Lê as definições do exemplo sem importar o cliente HTTP configurado no topo dele.
    tree = ast.parse((FONTE / "criar_tabelas.py").read_text())
    schema = ast.literal_eval(next(n.value for n in tree.body if isinstance(n, ast.Assign)
                                   and any(isinstance(t, ast.Name) and t.id == "TABELAS" for t in n.targets)))
    schema["feriados"] = [("data_iso", "string")]
    with (FONTE / "frequencia/unidades.csv").open(newline="") as f:
        cadastros = {"frequencia_unidades": list(csv.DictReader(f)),
                     "feriados": [{"data_iso": data} for data in FERIADOS]}
    gravar(ARQUIVOS / "cadastro.json", dict(schema=schema, cadastros=cadastros))
    for i, arquivo in enumerate(sorted(FONTE.glob("workflow*.json"))):
        w = json.loads(arquivo.read_text())
        w.update(id=IDS[i], active=False)
        inicio = w["nodes"][0]
        manual = novo("Testar com os dados da aula", "manualTrigger", 1, [0, inicio["position"][1]-200], {})
        w["nodes"].append(manual)
        ligar(w, manual["name"], w["connections"][inicio["name"]]["main"][0][0]["node"])
        if i == 0:
            definicoes = no(w, "Mês de referência")["parameters"]["assignments"]["assignments"]
            definicoes[0]["value"] = "={{ $execution.mode !== 'test' && $json.timestamp ? $now.minus({ months: 1 }).toFormat('yyyy-MM') : '2026-09' }}"
            definicoes[1]["value"] = str(destino)
            for n in w["nodes"]:
                if n["position"][0] >= 440:
                    n["position"][0] += 220
            feriados = novo("Calendário de feriados", "dataTable", 1.1, [440,100],
                {"operation":"get","dataTableId":{"__rl":True,"mode":"name","value":"feriados"},"returnAll":True})
            feriados["alwaysOutputData"] = True
            w["nodes"].append(feriados)
            ligar(w, "Mês de referência", feriados["name"])
            ligar(w, feriados["name"], "Unidades cadastradas")
            no(w, "Unidades cadastradas")["executeOnce"] = True
            consolidar = no(w, "Consolidar frequência")["parameters"]
            a = consolidar["jsCode"].index("const FERIADOS")
            b = consolidar["jsCode"].index("];", a) + 2
            consolidar["jsCode"] = consolidar["jsCode"][:a] + "const FERIADOS = $('Calendário de feriados').all().map(i => i.json.data_iso);" + consolidar["jsCode"][b:]
            # Quando todas as pastas estão vazias, o Merge de planilhas não recebe itens.
            ausente = no(w, "Unidade sem planilha")
            ausente.update(type="n8n-nodes-base.code", typeVersion=2, parameters={"jsCode": """for (const item of $input.all()) {
  if (item.json.error !== 'No file(s) found') {
    throw new Error('Falha de leitura em ' + item.json.unidade + ': ' + item.json.error);
  }
}
if ($('Ler planilha da unidade').all(0).length) return [];
return [{json: {sem_entregas: true}}];"""})
            ligar(w, ausente["name"], "Consolidar frequência")
            consolidar["jsCode"] = consolidar["jsCode"].replace("const r = item.json;",
                "const r = item.json;\n  if (r.sem_entregas) continue;")
            resumo = no(w, "Resumo do mês")
            relatorio = no(w,"Montar relatório")["parameters"]
            if usar_ia:
                resumo["parameters"]["modelId"]["value"] = modelo
                resumo["credentials"] = {"openAiApi":{"id":"aula15OpenAI0001","name":"OpenAI · Aula 15"}}
                # O modelo recebe apenas métricas e rótulos regionais. Exclui inclusive nomes de arquivos.
                prompt = resumo["parameters"]["responses"]["values"][1]
                prompt["content"] = prompt["content"].replace("JSON.stringify($json.por_unidade)", "JSON.stringify($json.por_unidade.map(({arquivos, ...totais}) => totais))")
            else:
                resumo.update(type="n8n-nodes-base.code", typeVersion=2, parameters={"jsCode":RESUMO})
                resumo.pop("credentials",None)
                js = relatorio["jsCode"]
                relatorio["jsCode"] = ("const c = $('Consolidar frequência').first().json;\n"
                    "const resumo = $input.first().json.texto;\n" + js[js.index("const linhas"):]).replace(
                    "`_Resumo redigido pelo modelo ${resposta.model} (${tokens} tokens) a partir dos números abaixo, sem nomes de servidores._`",
                    "'_Resumo local a partir dos totais da conferência. Uso de tokens: 0._'")
            w["settings"]["saveManualExecutions"] = True
        elif i == 2:
            no(w, "Listar workflows")["credentials"] = {"n8nApi":{"id":"aula15ApiKey0001","name":"API local · Aula 15"}}
            no(w, "Gravar backup")["parameters"]["fileName"] = "=" + str(ARQUIVOS / "backup") + "/{{ $binary.data.fileName }}"
        gravar(pasta_fluxos / arquivo.name, w)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destino", type=Path, default=AULA / "workflows")
    parser.add_argument("--ia", metavar="MODELO")
    args = parser.parse_args()
    preparar(args.destino, bool(args.ia), args.ia)
