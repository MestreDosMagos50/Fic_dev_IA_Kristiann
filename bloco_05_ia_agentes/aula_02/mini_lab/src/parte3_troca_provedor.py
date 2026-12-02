"""Parte 3 (item 9) — Troca de provedor da implementação vencedora.

A cadeia, o template e o esquema Pydantic são IMPORTADOS sem alteração; apenas a
linha que constrói o modelo muda. O destino é escolhido pela variável DESTINO_ALT:

    groq   -> openai/gpt-oss-20b na Groq            (GROQ_API_KEY)
    hf     -> openai/gpt-oss-20b no roteador HF     (HF_TOKEN)
    openai -> outro modelo da própria OpenAI        (OPENAI_API_KEY; padrão)

Execução:
    python src/parte3_troca_provedor.py
    DESTINO_ALT=groq python src/parte3_troca_provedor.py
"""
from __future__ import annotations

import os
import time

from langchain.chat_models import init_chat_model
from langchain_core.callbacks import get_usage_metadata_callback
from langchain_core.prompts import ChatPromptTemplate

from config import DADOS, RESULTADOS
from conferencia import carregar, conferir
from esquema import CAMPOS, INSTRUCAO, Documento

DESTINO = os.getenv("DESTINO_ALT", "openai")

# ----------------------------------------------------------------------------
# A ÚNICA linha alterada em relação à implementação C de parte3_medicao.py:
# modelo = init_chat_model(MODELO, model_provider="openai", timeout=60, max_retries=1)
# ----------------------------------------------------------------------------
if DESTINO == "groq":
    modelo = init_chat_model("openai/gpt-oss-20b", model_provider="groq", timeout=45, max_retries=0)
elif DESTINO == "hf":
    modelo = init_chat_model("openai/gpt-oss-20b:cheapest", model_provider="openai", api_key=os.getenv("HF_TOKEN"), base_url="https://router.huggingface.co/v1", timeout=60, max_retries=0)
else:
    modelo = init_chat_model(os.getenv("MODELO_ALT", "gpt-4.1-mini"), model_provider="openai", timeout=60, max_retries=1)

# Daqui para baixo, idêntico à implementação vencedora.
prompt = ChatPromptTemplate.from_messages([("system", INSTRUCAO), ("human", "{texto}")])
cadeia = prompt | modelo.with_structured_output(Documento)


def main() -> None:
    docs = carregar(DADOS)
    acertos = entrada = saida = 0
    inicio = time.perf_counter()
    for d in docs:
        with get_usage_metadata_callback() as cb:
            try:
                doc = cadeia.invoke({"texto": d["texto"]})
                prev = doc.model_dump()
            except Exception as e:
                print(f"  {d['id']}: {type(e).__name__}: {str(e)[:100]}")
                prev = None
        conf = conferir(prev, d["gabarito"])
        acertos += sum(conf.values())
        for u in cb.usage_metadata.values():
            entrada += u.get("input_tokens", 0)
            saida += u.get("output_tokens", 0)
        print(f"  {d['id']}: {sum(conf.values())}/{len(CAMPOS)}")
    dt = (time.perf_counter() - inicio) / len(docs)
    resumo = (f"Destino: {DESTINO} ({getattr(modelo, 'model_name', getattr(modelo, 'model', '?'))})\n"
              f"Campos corretos: {acertos}/{len(docs) * len(CAMPOS)} | entrada {entrada} | "
              f"saída {saida} | latência média {dt:.2f} s\n"
              "Linhas alteradas para trocar de provedor: 1 (a construção do modelo)\n")
    print("\n" + resumo)
    (RESULTADOS / f"troca_provedor_{DESTINO}.txt").write_text(resumo, encoding="utf-8")


if __name__ == "__main__":
    main()
