"""Relatórios derivados das execuções, preservando resultados não medidos como pendentes."""

from pathlib import Path


def gerar_relatorios(resultados: dict, destino: Path) -> None:
    destino.mkdir(parents=True, exist_ok=True)
    linhas = [
        "# Comparação de embeddings — Aula 11", "",
        "Medições das oito consultas semânticas; Q09 é analisada separadamente.", "",
        "| Modelo | Situação | Top-1 | MRR | Tempo total (s) | Preparação (s) |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for r in resultados.values():
        if r["status"] == "concluido":
            m, t = r["metricas"], r["tempos_s"]
            linhas.append(
                f"| {r['modelo']} | Medido | {m['acertos_top1']}/8 ({m['acerto_top1']:.1%}) "
                f"| {m['mrr']:.4f} | {t['total_semantico']:.4f} | {t['preparacao']:.4f} |"
            )
        else:
            linhas.append(f"| {r['modelo']} | {r['motivo']} | — | — | — | — |")
    linhas += [
        "", "Tempo total = embeddings dos 12 documentos + indexação + oito consultas sequenciais",
        "(embedding e busca). Preparação inclui imports, carga do modelo e abertura do banco;",
        "fica fora do total, mas é informada separadamente. Q09 também fica fora do total.",
        "O relatório JSON detalha cada etapa, versões e ambiente. Tempos dependem de cache,",
        "CPU, rede e estado prévio do banco. Esta é uma execução por modelo, sem inferência estatística.",
        "Acerto top-1 = acertos / 8. MRR = soma de 1/posição / 8; ausência vale zero.",
        "O ranking contém os 12 documentos: não se trata de MRR@3.", "",
    ]
    numero = ["# Consulta por número — Q09", ""]
    for r in resultados.values():
        if r["status"] != "concluido":
            numero += [f"{r['modelo']}: {r['motivo']}.", ""]
            continue
        linhas += [f"## {r['modelo']}", "",
                   "| Consulta | Correto | Primeiro retornado | Posição correta | Tempo (s) |",
                   "| --- | --- | --- | ---: | ---: |"]
        for q in r["consultas"]:
            linhas.append(
                f"| {q['id']} | {q['esperado']} | {q['ranking'][0]['id']} "
                f"| {q['posicao']} | {q['tempo_s']:.4f} |"
            )
        linhas.append("")
        q = r["consulta_numero"]
        numero += [
            f"## {r['modelo']}", "", f"Consulta: `{q['texto']}`; gabarito: `{q['esperado']}`.",
            f"Posição vetorial do gabarito: **{q['posicao']}**.",
            f"Resultado do filtro tipo + número + ano: `{q['ids_filtro']}`.", "",
            "| Posição vetorial | Documento | Cosseno |", "| ---: | --- | ---: |",
        ]
        for i, item in enumerate(q["ranking"][:3], 1):
            numero.append(f"| {i} | {item['id']} | {item['similaridade']:.6f} |")
        numero += ["", "A busca vetorial " + (
            "acertou a primeira posição nesta consulta." if q["posicao"] == 1
            else "não colocou a norma correta na primeira posição nesta consulta."
        )]
        numero += ["", "O filtro foi executado no Chroma, sobre os metadados indexados.", ""]
    numero += [
        "Acertos vetoriais em uma amostra não demonstram garantia para números. Embeddings",
        "aproximam significado; identificadores precisam de igualdade estruturada. Nesta",
        "citação pura, o filtro é suficiente. Consultas que misturem citação e assunto podem",
        "combinar busca textual e vetorial com RRF, como no anexo da aula. Não foi medida",
        "busca híbrida neste laboratório. Escores de modelos distintos não são comparáveis.", "",
    ]
    (destino / "quadro_comparativo.md").write_text("\n".join(linhas), encoding="utf-8")
    (destino / "consulta_por_numero.md").write_text("\n".join(numero), encoding="utf-8")
