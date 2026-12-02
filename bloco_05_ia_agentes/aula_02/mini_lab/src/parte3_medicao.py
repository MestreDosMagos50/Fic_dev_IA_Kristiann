"""Parte 3 — Medição: as três implementações sobre o mesmo conjunto e o mesmo modelo.

Adaptação do exemplo04.py da aula ao conjunto `dados/documentos_setor.jsonl`.

    A) SDK openai puro, esquema declarado em response_format
    B) LangChain + JsonOutputParser (pede JSON no texto, sem esquema)
    C) LangChain + with_structured_output(Documento)

Execução:
    python src/parte3_medicao.py
Saídas:
    resultados/medicao.json      — dados brutos por documento
    resultados/tabela_medicao.md — tabela pronta para o relatório
"""
from __future__ import annotations

import json
import sys
import time
from statistics import mean

from openai import OpenAI
from langchain.chat_models import init_chat_model
from langchain_core.callbacks import get_usage_metadata_callback
from langchain_core.output_parsers import JsonOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.exceptions import OutputParserException

from config import DADOS, MODELO, RESULTADOS, VOLUME_MENSAL, custo, exigir_chave
from conferencia import carregar, conferir
from esquema import CAMPOS, INSTRUCAO, INSTRUCAO_JSON, Documento

exigir_chave()

# ---------------------------------------------------------------- A) SDK puro
cliente = OpenAI(timeout=60, max_retries=1)


def sdk_puro(texto: str):
    r = cliente.chat.completions.parse(
        model=MODELO,
        messages=[{"role": "system", "content": INSTRUCAO},
                  {"role": "user", "content": texto}],
        response_format=Documento,
    )
    doc = r.choices[0].message.parsed
    return (doc.model_dump() if doc else None), doc is None, r.usage.prompt_tokens, r.usage.completion_tokens


# ------------------------------------------------------- LangChain (B e C)
modelo = init_chat_model(MODELO, model_provider="openai", timeout=60, max_retries=1)

prompt_json = ChatPromptTemplate.from_messages([("system", INSTRUCAO_JSON), ("human", "{texto}")])
prompt = ChatPromptTemplate.from_messages([("system", INSTRUCAO), ("human", "{texto}")])

cadeia_parser = prompt_json | modelo | JsonOutputParser()
cadeia_esquema = prompt | modelo.with_structured_output(Documento)


def _uso(cb) -> tuple[int, int]:
    u = cb.usage_metadata
    return (sum(v.get("input_tokens", 0) for v in u.values()),
            sum(v.get("output_tokens", 0) for v in u.values()))


def lc_parser(texto: str):
    with get_usage_metadata_callback() as cb:
        try:
            saida, invalido = cadeia_parser.invoke({"texto": texto}), False
        except OutputParserException:
            saida, invalido = None, True
    if saida is not None and not isinstance(saida, dict):
        saida, invalido = None, True
    return (saida, invalido, *_uso(cb))


def lc_esquema(texto: str):
    with get_usage_metadata_callback() as cb:
        doc = cadeia_esquema.invoke({"texto": texto})
    return (doc.model_dump() if doc else None), doc is None, *_uso(cb)


IMPLEMENTACOES = {
    "SDK openai puro": sdk_puro,
    "LangChain + JsonOutputParser": lc_parser,
    "LangChain + with_structured_output": lc_esquema,
}


def main() -> None:
    docs = carregar(DADOS)
    total_campos = len(docs) * len(CAMPOS)
    print(f"Modelo: {MODELO} | {len(docs)} documentos x {len(CAMPOS)} campos = {total_campos}\n")

    # Aquecimento (Seção 2.2): a primeira conexão paga o handshake TLS e é descartada.
    modelo.invoke("ok")

    brutos, linhas = {}, []
    for nome, fn in IMPLEMENTACOES.items():
        acertos = entrada = saida = invalidos = 0
        latencias, por_doc = [], []
        for d in docs:
            inicio = time.perf_counter()
            try:
                prev, inval, t_in, t_out = fn(d["texto"])
            except Exception as e:  # erro de API conta como extração perdida
                print(f"  [{nome}] {d['id']}: {type(e).__name__}: {e}", file=sys.stderr)
                prev, inval, t_in, t_out = None, True, 0, 0
            latencias.append(time.perf_counter() - inicio)
            conf = conferir(prev, d["gabarito"])
            acertos += sum(conf.values())
            entrada += t_in
            saida += t_out
            invalidos += int(inval)
            erros = [c for c, ok in conf.items() if not ok]
            por_doc.append({"id": d["id"], "previsto": prev, "erros": erros})
            print(f"  [{nome[:28]:<28}] {d['id']}: {sum(conf.values())}/{len(CAMPOS)}"
                  + (f"  erros={erros}" if erros else ""))
        us = custo(MODELO, entrada, saida)
        linha = {
            "implementacao": nome, "acertos": acertos, "total": total_campos,
            "json_invalido": invalidos, "entrada": entrada, "saida": saida,
            "latencia_media_s": round(mean(latencias), 2), "custo_usd": round(us, 5),
            "custo_mensal_usd": round(us / len(docs) * VOLUME_MENSAL, 2),
        }
        linhas.append(linha)
        brutos[nome] = {"resumo": linha, "documentos": por_doc}
        print()

    (RESULTADOS / "medicao.json").write_text(
        json.dumps({"modelo": MODELO, "resultados": brutos}, ensure_ascii=False, indent=2),
        encoding="utf-8")

    def br(x, casas=0):
        return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")

    md = [f"# Medição — Parte 3 (modelo `{MODELO}`, {len(docs)} documentos)\n",
          "| Implementação | Campos corretos | JSON inválido | Entrada | Saída | Latência | US$ nos "
          f"{len(docs)} | US$/mês ({br(VOLUME_MENSAL)} docs) |",
          "|---|---|---|---|---|---|---|---|"]
    for l in linhas:
        md.append(f"| {l['implementacao']} | {l['acertos']}/{l['total']} | {l['json_invalido']} | "
                  f"{br(l['entrada'])} | {br(l['saida'])} | {br(l['latencia_media_s'], 2)} s | "
                  f"{br(l['custo_usd'], 5)} | {br(l['custo_mensal_usd'], 2)} |")
    (RESULTADOS / "tabela_medicao.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
