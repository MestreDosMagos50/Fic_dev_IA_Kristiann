"""Extrai métricas e filas de uma execução do n8n salva com includeData=true."""
import argparse
import json
from collections import Counter
from pathlib import Path


def itens(execucoes, canal="main"):
    for execucao in execucoes:
        for saida in execucao.get("data", {}).get(canal, []):
            for item in saida or []:
                yield item["json"]


def tokens(objeto):
    usos = []
    for campo in ("usage", "tokenUsage", "tokenUsageEstimate"):
        uso = objeto.get(campo)
        if not isinstance(uso, dict):
            continue
        entrada = uso.get("input_tokens", uso.get("promptTokens", uso.get("inputTokens")))
        saida = uso.get("output_tokens", uso.get("completionTokens", uso.get("outputTokens")))
        if isinstance(entrada, int) and isinstance(saida, int):
            usos.append((entrada, saida))
    return next(iter(usos), None)


def medir(execution, volume):
    nos = execution.get("data", {}).get("resultData", {}).get("runData")
    if not nos:
        raise ValueError("A execução precisa incluir data.resultData.runData.")
    if "Classificar e-mail" in nos:
        nome = "Classificar e-mail"
        registros = list(itens(nos.get("Reunir classificação", [])))
        esperadas = {"URGENTE", "NORMAL", "INFORMATIVO"}
        prioridades = {
            reg["mensagem_id"]: reg["prioridade"] if reg["prioridade"] in esperadas else "REVISAR"
            for reg in registros
        }
        usos = [tokens(item) for item in itens(nos[nome])]
    elif "Classificar prioridade" in nos:
        nome = "Classificar prioridade"
        prioridades = {
            item["id"]: prioridade
            for fila, prioridade in (("URGENTE", "URGENTE"), ("NORMAL", "NORMAL"),
                                      ("INFORMATIVO", "INFORMATIVO"), ("Outra", "REVISAR"))
            for item in itens(nos.get(f"Fila {fila}", []))
        }
        usos = []
        for rodada in nos.get("OpenAI Chat Model", []):
            usos_saidas = [uso for item in itens([rodada], "ai_languageModel")
                           if (uso := tokens(item)) is not None]
            usos.extend(usos_saidas)
            if not usos_saidas:
                uso = tokens(rodada.get("metadata") or {})
                if uso is not None:
                    usos.append(uso)
    else:
        raise ValueError("Nenhum nó de classificação da Aula 14 foi encontrado.")

    entradas = list(itens(nos.get("E-mail recebido", [])))
    n = len(entradas)
    completos = bool(n and len(usos) >= n and None not in usos)
    entrada, saida = (sum(t[0] for t in usos), sum(t[1] for t in usos)) if completos else (None, None)
    return {
        "execucao": execution.get("id"),
        "classificador": nome,
        "tempo_no_segundos": sum(r.get("executionTime", 0) for r in nos[nome]) / 1000,
        "total_entrada": n,
        "filas": dict(Counter(prioridades.values())),
        "prioridades_por_mensagem": prioridades,
        "tokens_entrada": entrada,
        "tokens_saida": saida,
        "volume_mensal": volume,
        "custo_mensal_usd_sem_cache": round((entrada * 0.20 + saida * 1.20) * volume / n / 1e6, 6)
        if completos else None,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("execucao", type=Path)
    cli.add_argument("--volume-mensal", type=int, default=660)
    args = cli.parse_args()
    if args.volume_mensal < 0:
        cli.error("O volume mensal deve ser positivo ou zero.")
    try:
        resultado = medir(json.loads(args.execucao.read_text(encoding="utf-8")), args.volume_mensal)
    except (ValueError, KeyError, OSError) as erro:
        cli.error(str(erro))
    print(json.dumps(resultado, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
