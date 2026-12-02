#!/usr/bin/env python3
"""Exporta documentos de saída e estado da aula 12 para a interface local.

Não lê pedidos brutos nem credenciais e não executa o OpenCode.
"""
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re

AULA = Path(__file__).resolve().parent


def coletar(aula=AULA):
    lab = aula / "mini_lab"
    evidencias = aula / "evidencias"
    config = json.loads((lab / "opencode.json").read_text())
    referencia_atual = date.fromisoformat((lab / "calendario/referencia.txt").read_text().strip()).strftime("%d/%m/%Y")
    agentes = [{"nome": "assessor", "modo": "primary", "modelo": config["agent"]["assessor"]["model"],
                "descricao": config["agent"]["assessor"]["description"],
                "prompt": (lab / "prompts/assessor.md").read_text()}]
    for path in sorted((lab / ".opencode/agents").glob("*.md")):
        _, cabecalho, corpo = path.read_text().split("---", 2)
        campos = dict(re.findall(r"^(description|mode|model):\s*(.+)$", cabecalho, re.M))
        agentes.append({"nome": path.stem, "modo": campos["mode"], "modelo": campos["model"],
                        "descricao": campos["description"], "prompt": corpo.strip()})
    minutas = [{"protocolo": path.stem, "texto": path.read_text()}
               for path in sorted((lab / "minutas").glob("PED-????-????.md"))]
    ultima = (evidencias / "ultima_execucao.txt").read_text().strip()
    if not re.fullmatch(r"execucao_\d{8}T\d{12}Z", ultima):
        raise ValueError("Nome de pasta de evidência inválido.")
    pasta = evidencias / ultima
    comparacao = json.loads((pasta / "comparacao.json").read_text())
    registro_comparacao = (pasta / "comparacao.md").read_text()
    data_registro = re.search(r"Referência fixa:\s*(\d{2}/\d{2}/\d{4})", registro_comparacao)
    referencia_execucao = comparacao.get("referencia") or (data_registro[1] if data_registro else "Não informada")
    historica = referencia_execucao != referencia_atual
    rodadas = []
    saidas = [{"id": "local", "nome": "Minutas locais", "minutas": minutas,
               "referencia": referencia_atual, "historica": False,
               "quadro": (lab / "relatorios/quadro-semanal.md").read_text()}]
    tarefas = []
    for rodada in comparacao["rodadas"]:
        medicao = rodada.get("medicao")
        principal = medicao["sessoes"][0] if medicao and medicao.get("sessoes") else {}
        rodadas.append({"modo": rodada["modo"], "agente": rodada["agente"],
                        "concluida": rodada["concluida"], "codigo": rodada["codigo_saida"],
                        "terminou": rodada.get("terminou", False),
                        "validacao": rodada.get("validacao"),
                        "avisos": sorted(set(a for s in (medicao or {}).get("sessoes", []) for a in s.get("avisos", []))),
                        "delegacoes": rodada["delegacoes"], "sessao": rodada["sessao"],
                        "contexto": principal.get("contexto_final_estimado"),
                        "custo": medicao.get("total_usd") if medicao else None})
        resultados = pasta / rodada["modo"] / "resultados"
        documentos = [{"protocolo": p.stem, "texto": p.read_text()}
                      for p in sorted((resultados / "minutas").glob("PED-????-????.md"))]
        quadro = resultados / "relatorios/quadro-semanal.md"
        if documentos:
            saidas.append({"id": rodada["modo"], "nome": "Equipe OpenCode" if rodada["modo"] == "equipe" else "Build sozinho",
                           "referencia": referencia_execucao, "historica": historica,
                           "minutas": documentos, "quadro": quadro.read_text() if quadro.exists() else "Quadro ausente."})
        registro = pasta / rodada["modo"] / "delegacoes.json"
        if registro.is_file():
            tarefas.extend(json.loads(registro.read_text()))
    conferidas = json.loads((evidencias / "permissoes_conferidas.json").read_text())
    return {"gerado_em": datetime.now(timezone.utc).isoformat(), "referencia": referencia_atual, "agentes": agentes,
            "minutas": minutas, "saidas": saidas, "delegacoes": tarefas,
            "prazos": json.loads((evidencias / "prazos_conferidos.json").read_text()),
            "quadro": (lab / "relatorios/quadro-semanal.md").read_text(),
            "origem": json.loads((evidencias / "origem_resultados_locais.json").read_text())["origem"],
            "validacao": json.loads((evidencias / "validacao_resultados_locais.json").read_text()),
            "permissoes": {"total": len(conferidas["checagens"]), "aprovado": conferidas["aprovado"]},
            "testes": (evidencias / "testes.txt").read_text(),
            "resolucao": (aula / "RESOLUCAO.md").read_text(),
            "execucao": {"pasta": ultima, "comparavel": comparacao["comparavel"],
                         "referencia": referencia_execucao, "historica": historica,
                         "integridade": comparacao["entradas_preservadas"], "rodadas": rodadas,
                         "comparacao": registro_comparacao,
                         "log_equipe": (pasta / "equipe/terminal.stderr.txt").read_text()[-4000:],
                         "log_solo": (pasta / "solo/terminal.stderr.txt").read_text()[-4000:]}}


def exportar(aula=AULA, destino=None):
    destino = destino or aula.parent / "mini_lab/interface/dados-aula12.js"
    texto = json.dumps(coletar(aula), ensure_ascii=False, indent=2)
    texto = texto.replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    destino.write_text("window.AULA12_DADOS = " + texto + ";\n")
    return destino


if __name__ == "__main__":
    print("Aula 12 atualizada na interface:", exportar())
