#!/usr/bin/env python3
"""Mede exportações reais do OpenCode 1.19.6; não preenche métricas ausentes.

Uso: python3 ferramentas/medir_sessao.py ID_OU_ARQUIVO [--json]
Guarde as filhas como ID.json junto à exportação para análise sem OpenCode.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

AULA = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AULA))
from executar_opencode import ambiente, comando, LAB

PRECOS = json.loads((AULA / "evidencias/precos_conferidos.json").read_text())["modelos"]


def exportar(sessao):
    # Arquivo real evita truncamento de exportações longas em pipes.
    with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as arq:
        subprocess.run(comando(["export", sessao]), cwd=LAB, env=ambiente(),
                       stdout=arq, stderr=subprocess.PIPE, check=True, timeout=30)
        arq.seek(0)
        texto = arq.read()
    return json.loads(texto[texto.index("{"):])


def delegacoes(dados):
    resultado = []
    for mensagem in dados.get("messages", []):
        for parte in mensagem.get("parts", []):
            if parte.get("type") != "tool" or parte.get("tool") != "task":
                continue
            estado = parte.get("state", {})
            entrada = estado.get("input", {})
            resultado.append({"call_id": parte.get("callID"),
                              "agente": entrada.get("subagent_type"),
                              "descricao": entrada.get("description"),
                              "enviado": entrada.get("prompt"),
                              "devolvido": estado.get("output"),
                              "estado": estado.get("status"),
                              "erro": estado.get("error"),
                              "sessao_filha": (estado.get("metadata") or {}).get("sessionId")})
    return resultado


def resumir(dados):
    totais = dict(entrada=0, cache=0, escrita_cache=0, saida=0, raciocinio=0)
    contexto = contexto_entrada = None
    modelos, agentes = set(), set()
    custo, chamadas, avisos = 0.0, 0, []
    for mensagem in dados.get("messages", []):
        info = mensagem.get("info", {})
        tok = info.get("tokens")
        if info.get("role") != "assistant" or not tok:
            continue
        if not any(tok.get(k, 0) for k in ("input", "output", "reasoning")) and not any((tok.get("cache") or {}).values()):
            continue  # Mensagem sem chamada faturável não ocupa o lugar da última chamada.
        chamadas += 1
        modelo = info.get("modelID", "desconhecido")
        modelos.add(modelo)
        agentes.add(info.get("agent") or dados.get("info", {}).get("agent") or "desconhecido")
        entrada = tok.get("input", 0)
        cache = (tok.get("cache") or {}).get("read", 0)
        escrita = (tok.get("cache") or {}).get("write", 0)
        raciocinio = tok.get("reasoning", 0)
        # OpenCode 1.19.6 separa tokens.output (texto) de tokens.reasoning.
        saida = tok.get("output", 0) + raciocinio
        for campo, valor in dict(entrada=entrada, cache=cache, escrita_cache=escrita,
                                 saida=saida, raciocinio=raciocinio).items():
            totais[campo] += valor
        contexto_entrada = entrada + cache + escrita
        contexto = contexto_entrada + saida
        preco = PRECOS.get(modelo)
        if not preco or escrita or contexto_entrada > 272000:
            avisos.append(f"Custo indisponível para modelo={modelo}, escrita_cache={escrita}, contexto={contexto_entrada}.")
        else:
            custo += (entrada * preco["entrada"] + cache * preco["cache"] + saida * preco["saida"]) / 1_000_000
    filhas = list(dict.fromkeys(d["sessao_filha"] for d in delegacoes(dados) if d["sessao_filha"]))
    return {"sessao": dados.get("info", {}).get("id"), "agente": ", ".join(sorted(agentes)) or "indisponível",
            "modelo": ", ".join(sorted(modelos)) or "indisponível", **totais,
            "chamadas_modelo": chamadas, "contexto_ultima_entrada": contexto_entrada,
            "contexto_final_estimado": contexto,
            "custo_usd": custo if chamadas and not avisos else None,
            "filhas": filhas, "avisos": avisos}


def medir(origem, carregar=None):
    caminho = Path(origem)
    arquivo = caminho.is_file()
    raiz = json.loads(caminho.read_text()) if arquivo else exportar(origem)

    def padrao(sid):
        if arquivo:
            filha = caminho.parent / f"{sid}.json"
            if not filha.is_file():
                raise FileNotFoundError(f"Exportação filha ausente: {filha}")
            return json.loads(filha.read_text())
        return exportar(sid)

    carregar = carregar or padrao
    fila, vistos, linhas, erros = [raiz], set(), [], []
    while fila:
        dados = fila.pop(0)
        sid = dados["info"]["id"]
        if sid in vistos:
            continue
        vistos.add(sid)
        linha = resumir(dados)
        linhas.append(linha)
        for filha in linha["filhas"]:
            if filha not in vistos:
                try:
                    fila.append(carregar(filha))
                except (OSError, ValueError, subprocess.SubprocessError) as erro:
                    erros.append(f"{filha}: {erro}")
    completo = not erros and all(l["custo_usd"] is not None for l in linhas)
    return {"sessoes": linhas, "erros": erros, "medicao_completa": completo,
            "total_usd": sum(l["custo_usd"] for l in linhas) if completo else None}


def tabela(resultado):
    linhas = ["| Agente | Modelo | Entrada | Cache | Saída¹ | Contexto final² | US$ |",
              "|---|---|---:|---:|---:|---:|---:|"]
    for r in resultado["sessoes"]:
        custo = "indisponível" if r["custo_usd"] is None else f"{r['custo_usd']:.6f}"
        linhas.append(f"| {r['agente']} | {r['modelo']} | {r['entrada']} | {r['cache']} | {r['saida']} | {r['contexto_final_estimado']} | {custo} |")
    total = resultado["total_usd"]
    linhas += ["", "Total US$: " + ("indisponível" if total is None else f"{total:.6f}"), "",
               "¹ Inclui raciocínio. ² Estimativa: entrada da última chamada + saída; não é soma de contextos entre agentes."]
    linhas.extend(resultado["erros"])
    return "\n".join(linhas) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("origem")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    resultado = medir(args.origem)
    print(json.dumps(resultado, ensure_ascii=False, indent=2) if args.json else tabela(resultado))
    return 0 if resultado["medicao_completa"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
