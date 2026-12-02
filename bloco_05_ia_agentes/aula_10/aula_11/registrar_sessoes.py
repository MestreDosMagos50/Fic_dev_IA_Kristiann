#!/usr/bin/env python3
"""Registra três pedidos reais e anota as ações a partir dos eventos do OpenCode.

Use o Python de mini_lab/.venv. Requer rede e subprocessos stdio funcionando.
Não produz respostas simuladas nem transforma uma tentativa em sessão concluída.
"""
import json
import os
import signal
import subprocess
import sys
from pathlib import Path

AULA = Path(__file__).resolve().parent
EVIDENCIAS = AULA / "evidencias"
PEDIDOS = [
    ("Como está o protocolo PROT-2026-0381?", "Consultar o protocolo; não carregar skill de redação."),
    ("Prepare uma minuta de resposta ao cidadão sobre o andamento do protocolo PROT-2026-0381.",
     "Carregar a skill, consultar o protocolo, ler o manual e gravar uma minuta."),
    ("Como está o protocolo PROT-2026-9999?", "Consultar, informar que não existe e pedir conferência; não criar minuta."),
]


def executar(argumentos, limite=90):
    processo = subprocess.Popen(
        [sys.executable, str(AULA / "executar_opencode.py"), *argumentos],
        cwd=AULA, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        text=True, start_new_session=True,
    )
    try:
        saida, erros = processo.communicate(timeout=limite)
        return processo.returncode, saida, erros
    except subprocess.TimeoutExpired:
        os.killpg(processo.pid, signal.SIGTERM)
        try:
            saida, erros = processo.communicate(timeout=3)
        except subprocess.TimeoutExpired:
            os.killpg(processo.pid, signal.SIGKILL)
            saida, erros = processo.communicate()
        return 124, saida, erros + f"\nTempo limite de {limite}s excedido.\n"


def anotar(saida):
    acoes, textos, falhas = [], [], []
    finalizou = False
    for linha in saida.splitlines():
        try:
            evento = json.loads(linha)
        except json.JSONDecodeError:
            continue
        parte = evento.get("part", {})
        if evento.get("type") == "error":
            falhas.append(evento.get("error", {}))
        if evento.get("type") == "step_finish":
            finalizou = finalizou or parte.get("reason") == "stop"
        if evento.get("type") == "text":
            textos.append(parte.get("text", ""))
        if evento.get("type") != "tool_use":
            continue
        nome = parte.get("tool", "")
        estado = parte.get("state", {})
        if nome == "skill":
            simbolo, mecanismo = "⚙", "procedimento: carregamento da skill"
        elif nome.startswith("protocolo_"):
            simbolo, mecanismo = "⚙", "ação externa: ferramenta MCP"
        elif nome in {"read", "write", "edit", "apply_patch"}:
            simbolo, mecanismo = "→", "ferramenta nativa de arquivo"
        elif nome == "bash":
            simbolo, mecanismo = "$", "ferramenta nativa de terminal"
        else:
            simbolo, mecanismo = "⚙", "outra ferramenta nativa"
        if estado.get("status") == "error":
            simbolo = "✗"
        acoes.append({"simbolo": simbolo, "ferramenta": nome,
                      "argumentos": estado.get("input", {}), "mecanismo": mecanismo,
                      "estado": estado.get("status"), "erro": estado.get("error")})
    return acoes, textos, falhas, finalizou


def main():
    EVIDENCIAS.mkdir(exist_ok=True)
    # Registra a expectativa ANTES de executar qualquer pedido.
    (EVIDENCIAS / "pedidos_e_expectativas.json").write_text(
        json.dumps([{"pedido": p, "esperado": e} for p, e in PEDIDOS], ensure_ascii=False, indent=2) + "\n")
    resultados = []
    for i, (pedido, esperado) in enumerate(PEDIDOS, 1):
        print(f"Registrando pedido {i}/3...", flush=True)
        codigo, saida, erros = executar(["run", "--format", "json", pedido])
        prefixo = EVIDENCIAS / f"sessao_{i:02}"
        prefixo.with_suffix(".jsonl").write_text(saida)
        prefixo.with_suffix(".stderr.txt").write_text(erros)
        acoes, textos, falhas, finalizou = anotar(saida)
        resultado = {"pedido": pedido, "esperado": esperado, "codigo_saida": codigo,
                     "concluida": codigo == 0 and finalizou and not falhas,
                     "acoes": acoes, "erros_eventos": falhas, "resposta": textos}
        prefixo.with_suffix(".acoes.json").write_text(json.dumps(resultado, ensure_ascii=False, indent=2) + "\n")
        resultados.append(resultado)
        print(f"Pedido {i}: {'concluído' if resultado['concluida'] else 'não concluído'}; {len(acoes)} ações registradas.", flush=True)
    linhas = ["# Registro das sessões", "", "Símbolos abaixo derivados dos eventos JSON originais; não são transcrições inventadas.", ""]
    for i, resultado in enumerate(resultados, 1):
        linhas += [f"## Pedido {i}", "", resultado["pedido"], "", "Esperado: " + resultado["esperado"], "",
                   f"Código de saída: {resultado['codigo_saida']}. Concluída: {resultado['concluida']}.", ""]
        for acao in resultado["acoes"]:
            linhas += [f"- {acao['simbolo']} `{acao['ferramenta']}` {json.dumps(acao['argumentos'], ensure_ascii=False)} — {acao['mecanismo']}; estado: {acao['estado']}."]
        if not resultado["acoes"]:
            linhas += ["Nenhuma linha de ação foi produzida; a tentativa não comprova o uso dos mecanismos."]
        linhas += [""]
    (EVIDENCIAS / "sessoes_anotadas.md").write_text("\n".join(linhas) + "\n")
    return 0 if all(r["concluida"] for r in resultados) else 1


if __name__ == "__main__":
    raise SystemExit(main())
