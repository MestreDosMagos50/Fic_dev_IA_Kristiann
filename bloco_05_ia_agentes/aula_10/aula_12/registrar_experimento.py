#!/usr/bin/env python3
"""Roda equipe e build, preserva saídas, exporta filhas e mede sessões reais."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys

from executar_opencode import AULA, LAB, ambiente, comando
from validar_resultados import validar
sys.path.insert(0, str(LAB / "ferramentas"))
from medir_sessao import delegacoes, medir, tabela
from prazo import referencia


def gravar(path, dados):
    path.write_text(json.dumps(dados, ensure_ascii=False, indent=2) + "\n")


def executar(args, pasta, nome, limite):
    env = ambiente(args[0] == "run")
    saida, erro = pasta / f"{nome}.stdout.txt", pasta / f"{nome}.stderr.txt"
    with saida.open("w") as out, erro.open("w") as err:
        processo = subprocess.Popen(comando(args), cwd=LAB, env=env, stdout=out,
                                    stderr=err, start_new_session=True)
        try:
            codigo = processo.wait(timeout=limite)
        except subprocess.TimeoutExpired:
            os.killpg(processo.pid, signal.SIGTERM)
            try:
                processo.wait(timeout=3)
            except subprocess.TimeoutExpired:
                os.killpg(processo.pid, signal.SIGKILL)
                processo.wait()
            codigo = 124
            err.write(f"\nTempo limite de {limite}s excedido.\n")
    # Não gravamos o ambiente. Redação defensiva apenas se o binário ecoar a chave.
    chave = env.get("OPENAI_API_KEY")
    if chave:
        for path in (saida, erro):
            texto = path.read_text()
            if chave in texto:
                path.write_text(texto.replace(chave, "[CREDENCIAL REMOVIDA]"))
    return codigo, saida.read_text()


def arquivar_saidas(destino):
    for nome in ("minutas", "relatorios"):
        pasta = LAB / nome
        (destino / nome).mkdir(parents=True, exist_ok=True)
        for path in pasta.iterdir():
            shutil.move(str(path), destino / nome / path.name)


def exportar_arvore(sid, pasta):
    fila, vistos, tarefas, erros = [sid], set(), [], []
    while fila:
        atual = fila.pop(0)
        if atual in vistos:
            continue
        vistos.add(atual)
        codigo, texto = executar(["export", atual], pasta, f"export-{atual}", 30)
        try:
            if codigo:
                raise ValueError(f"export retornou {codigo}")
            dados = json.loads(texto[texto.index("{"):])
            gravar(pasta / f"{atual}.json", dados)
        except ValueError as erro:
            erros.append(f"{atual}: {erro}")
            continue
        for tarefa in delegacoes(dados):
            tarefas.append({"sessao_pai": atual, **tarefa})
            if tarefa["sessao_filha"]:
                fila.append(tarefa["sessao_filha"])
    gravar(pasta / "delegacoes.json", tarefas)
    linhas = ["# Delegações extraídas das sessões exportadas", ""]
    for i, tarefa in enumerate(tarefas, 1):
        linhas += [f"## {i}. {tarefa['agente']} — {tarefa['estado']}", "",
                   "Texto enviado:", "", "```text", tarefa["enviado"] or "", "```", "",
                   "Resultado recebido:", "", "```text", tarefa["devolvido"] or tarefa["erro"] or "", "```", ""]
    if not tarefas:
        linhas += ["Nenhuma delegação disponível nesta tentativa."]
    (pasta / "delegacoes.md").write_text("\n".join(linhas) + "\n")
    return tarefas, erros


def hashes_entradas():
    return {str(p.relative_to(LAB)): hashlib.sha256(p.read_bytes()).hexdigest()
            for nome in ("pedidos", "modelos", "calendario", "ferramentas", "prompts", ".opencode")
            for p in sorted((LAB / nome).rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--limite", type=int, default=600, help="limite de segundos por rodada")
    args = parser.parse_args()
    data_referencia = referencia()
    if args.limite < 1:
        parser.error("limite deve ser positivo")
    destino = AULA / "evidencias" / ("execucao_" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    destino.mkdir()
    antes = hashes_entradas()
    gravar(destino / "hashes_antes.json", antes)
    resultados = []
    arquivar_saidas(destino / "saidas_anteriores")
    try:
        for modo, agente, cmd in (("equipe", "assessor", "rotina-semanal"), ("solo", "build", "rotina-solo")):
            pasta = destino / modo
            pasta.mkdir()
            print(f"Executando {modo}: {agente}, comando /{cmd}...", flush=True)
            codigo, texto = executar(["run", "--format", "json", "--agent", agente,
                                      "--title", f"Aula12 {modo} {destino.name}", "--command", cmd],
                                     pasta, "terminal", args.limite)
            eventos = []
            for linha in texto.splitlines():
                try:
                    eventos.append(json.loads(linha))
                except ValueError:
                    pass
            ids = [e["sessionID"] for e in eventos if e.get("sessionID")]
            sid = ids[0] if ids else None
            terminou = any(e.get("type") == "step_finish" and e.get("part", {}).get("reason") == "stop" for e in eventos)
            erros_eventos = [e for e in eventos if e.get("type") == "error"]
            tarefas, erros_export = [], []
            if sid:
                tarefas, erros_export = exportar_arvore(sid, pasta)
            else:
                gravar(pasta / "delegacoes.json", [])
                (pasta / "delegacoes.md").write_text("# Delegações\n\nA tentativa não produziu identificador de sessão; não há delegações exportadas.\n")
            medicao = None
            if sid and (pasta / f"{sid}.json").is_file():
                medicao = medir(str(pasta / f"{sid}.json"))
                gravar(pasta / "consumo.json", medicao)
                (pasta / "consumo.md").write_text(tabela(medicao))
            arquivar_saidas(pasta / "resultados")
            minutas = list((pasta / "resultados/minutas").glob("PED-*.md"))
            quadro = pasta / "resultados/relatorios/quadro-semanal.md"
            agentes = {t["agente"] for t in tarefas if t["estado"] == "completed"}
            contagens = {a: sum(t["agente"] == a and t["estado"] == "completed" for t in tarefas) for a in agentes}
            delegacao_ok = (not tarefas) if modo == "solo" else (
                contagens.get("conferente-prazos", 0) >= 1
                and contagens.get("redator-oficios", 0) >= 4
                and contagens.get("revisor-lgpd", 0) >= 4)
            validacao = validar(pasta / "resultados", data_referencia)
            gravar(pasta / "validacao_resultados.json", validacao)
            concluida = bool(codigo == 0 and terminou and not erros_eventos and len(minutas) == 4
                             and quadro.is_file() and not erros_export and delegacao_ok
                             and validacao["valido"] and medicao and medicao["medicao_completa"])
            resultado = {"modo": modo, "agente": agente, "comando": cmd, "codigo_saida": codigo,
                         "referencia": data_referencia.strftime("%d/%m/%Y"),
                         "sessao": sid, "terminou": terminou, "concluida": concluida,
                         "delegacoes": len(tarefas), "erros_exportacao": erros_export,
                         "erros_eventos": erros_eventos, "minutas": len(minutas),
                         "validacao": validacao, "medicao": medicao}
            gravar(pasta / "resultado.json", resultado)
            resultados.append(resultado)
            print(f"{modo}: concluída={concluida}; código={codigo}; delegações={len(tarefas)}.", flush=True)
    finally:
        # Restaura as saídas que existiam antes da experiência; cada rodada fica arquivada.
        for nome in ("minutas", "relatorios"):
            for path in (destino / "saidas_anteriores" / nome).iterdir():
                shutil.move(str(path), LAB / nome / path.name)
    depois = hashes_entradas()
    gravar(destino / "hashes_depois.json", depois)
    integridade = antes == depois
    comparavel = len(resultados) == 2 and all(r["concluida"] for r in resultados) and integridade
    comparacao = {"rodadas": resultados, "referencia": data_referencia.strftime("%d/%m/%Y"),
                  "entradas_preservadas": integridade, "comparavel": comparavel}
    gravar(destino / "comparacao.json", comparacao)
    linhas = ["# Comparação equipe × build", "", f"Referência fixa: {data_referencia:%d/%m/%Y}. Mesmo modelo, quatro pedidos e calendário.", "",
              "| Execução | Concluída | Delegações | Contexto principal | Custo total US$ |",
              "|---|---|---:|---:|---:|"]
    for r in resultados:
        m = r["medicao"]
        contexto = m["sessoes"][0]["contexto_final_estimado"] if m else "indisponível"
        custo = m["total_usd"] if m else "indisponível"
        linhas.append(f"| {r['modo']} | {r['concluida']} | {r['delegacoes']} | {contexto} | {custo} |")
    linhas += ["", "Entradas preservadas: " + str(integridade) + ".", "",
               "Comparação disponível." if comparavel else "Comparação inconclusiva: não interpretar tentativas incompletas como custo zero ou sucesso.",
               "Consulte os logs e as delegações de cada rodada; a análise qualitativa deve usar esses registros reais."]
    (destino / "comparacao.md").write_text("\n".join(linhas) + "\n")
    (AULA / "evidencias/ultima_execucao.txt").write_text(destino.name + "\n")
    print(f"Evidências: {destino}", flush=True)
    return 0 if comparavel else 1


if __name__ == "__main__":
    raise SystemExit(main())
