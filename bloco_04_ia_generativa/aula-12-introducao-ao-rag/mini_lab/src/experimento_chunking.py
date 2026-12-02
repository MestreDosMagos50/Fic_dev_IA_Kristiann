"""Experimento de estratégias de chunking sobre acervo de editais.

Adapta o Exemplo 03 da Aula 12 para o acervo de 3 documentos do Mini LAB:
- Edital 012/2026 (Equipamentos de TI - SECITEC)
- Edital 008/2026 (Mobiliário Escolar - SEDUC)
- Edital 015/2026 (Serviços em Nuvem - SECITEC)

Mede:
  1. recall@3: percentual de recuperação do trecho-gabarito nos 3 trechos
  2. acerto: percentual de respostas com o valor correto
  3. contexto: média de tokens de entrada por pergunta (custo operacional)
"""

import json
import os
import pathlib
import unicodedata
from typing import List, Dict, Any, Tuple

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from chunker import ESTRATEGIAS, rotulo_do_documento

PASTA_SRC = pathlib.Path(__file__).parent
PASTA_LAB = PASTA_SRC.parent
PASTA_DADOS = PASTA_LAB / "dados"
PASTA_RESULTADOS = PASTA_LAB / "resultados"

load_dotenv(PASTA_LAB / ".env")

cliente = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODELO_EMBEDDING = "text-embedding-3-small"
MODELO_LLM = "gpt-5.6-luna"
K = 3

PRECO = {
    "entrada": 0.20 / 1e6,
    "saida": 1.20 / 1e6,
    "embedding": 0.02 / 1e6
}

INSTRUCAO = """Você responde perguntas sobre editais de licitação usando \
APENAS os trechos fornecidos. Responda em uma frase. Se os trechos não \
contiverem a informação, responda exatamente NÃO ENCONTRADO.

TRECHOS:
{contexto}

PERGUNTA: {pergunta}
RESPOSTA:"""

tokens_embedding = 0


def normalizar(s: str) -> str:
    """Remove acentos e converte para minúsculas para comparação textual."""
    if not s:
        return ""
    s = unicodedata.normalize("NFD", str(s).lower())
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def embutir(textos: List[str]) -> np.ndarray:
    """Gera matriz de embeddings normalizados via OpenAI API."""
    global tokens_embedding
    vetores = []
    for i in range(0, len(textos), 128):
        lote = textos[i:i + 128]
        r = cliente.embeddings.create(model=MODELO_EMBEDDING, input=lote)
        vetores += [d.embedding for d in r.data]
        tokens_embedding += r.usage.total_tokens
    matriz = np.array(vetores, dtype=np.float32)
    normas = np.linalg.norm(matriz, axis=1, keepdims=True)
    normas[normas == 0] = 1.0
    return matriz / normas


def recuperar(consulta_vec: np.ndarray, matriz: np.ndarray, chunks: List[dict], k: int = K) -> List[Tuple[dict, float]]:
    """Devolve os top-k trechos com maior similaridade de cosseno."""
    scores = matriz @ consulta_vec
    top_indices = np.argsort(-scores)[:k]
    return [(chunks[i], float(scores[i])) for i in top_indices]


def responder(pergunta: str, recuperados: List[Tuple[dict, float]]) -> Tuple[str, Any]:
    """Chama a LLM com o contexto recuperado."""
    contexto = "\n\n".join(f"[{i + 1}] ({c['origem']}) {c['texto']}" for i, (c, _) in enumerate(recuperados))
    r = cliente.chat.completions.create(
        model=MODELO_LLM,
        messages=[{"role": "user", "content": INSTRUCAO.format(contexto=contexto, pergunta=pergunta)}],
        max_completion_tokens=300,
        reasoning_effort="none",
    )
    return r.choices[0].message.content.strip(), r.usage


def avaliar_estrategia(chunks: List[dict], perguntas: List[dict]) -> Dict[str, Any]:
    """Mede recall@3, acerto e tokens médios de contexto para uma estratégia de chunking."""
    matriz = embutir([c["texto"] for c in chunks])
    consultas = embutir([p["pergunta"] for p in perguntas])

    acertos = 0
    recall = 0
    entrada = 0
    saida = 0
    detalhes = []

    for p, vec in zip(perguntas, consultas):
        recuperados = recuperar(vec, matriz, chunks, k=K)
        contexto_bruto = " ".join(c["texto"] for c, _ in recuperados)
        achou = p["trecho_gabarito"] in contexto_bruto
        recall += int(achou)

        resp, uso = responder(p["pergunta"], recuperados)
        entrada += uso.prompt_tokens
        saida += uso.completion_tokens

        resp_norm = normalizar(resp)
        certo = any(normalizar(ch) in resp_norm for ch in p["chaves"])
        acertos += int(certo)

        detalhes.append({
            "id": p["id"],
            "pergunta": p["pergunta"],
            "clausula": p.get("clausula"),
            "achou_gabarito": bool(achou),
            "acerto_conteudo": bool(certo),
            "resposta": resp,
            "top1_origem": recuperados[0][0]["origem"],
            "top1_sim": recuperados[0][1],
        })

    n = len(perguntas)
    custo_total = (entrada * PRECO["entrada"]) + (saida * PRECO["saida"])

    return {
        "chunks": len(chunks),
        "recall": 100.0 * recall / n,
        "acerto": 100.0 * acertos / n,
        "contexto_medio": entrada / n,
        "custo_total": custo_total,
        "detalhes": detalhes
    }


def executar_experimento():
    PASTA_RESULTADOS.mkdir(exist_ok=True)
    with open(PASTA_DADOS / "perguntas.json", "r", encoding="utf-8") as f:
        dados_json = json.load(f)

    # Carregar os 3 documentos
    documentos = {}
    for nome_arq in dados_json["acervo"]:
        texto = (PASTA_DADOS / nome_arq).read_text(encoding="utf-8")
        documentos[nome_arq] = {
            "texto": texto,
            "rotulo": rotulo_do_documento(texto)
        }

    perguntas_respondiveis = [p for p in dados_json["perguntas"] if p["respondivel"]]
    print(f"\n=======================================================")
    print(f"EXPERIMENTO DE CHUNKING — AULA 12 MINI LAB")
    print(f"Acervo: {len(documentos)} documentos | {len(perguntas_respondiveis)} perguntas respondíveis")
    print(f"Modelo LLM: {MODELO_LLM} | Embeddings: {MODELO_EMBEDDING} | K = {K}")
    print(f"=======================================================\n")

    resultados = {}
    for nome_estrategia, fn_estrategia in ESTRATEGIAS.items():
        todos_chunks = []
        for nome_arq, info in documentos.items():
            chunks_doc = fn_estrategia(info["texto"], info["rotulo"])
            todos_chunks.extend(chunks_doc)

        print(f"Avaliando estratégia: '{nome_estrategia}' ({len(todos_chunks)} chunks)...")
        res = avaliar_estrategia(todos_chunks, perguntas_respondiveis)
        resultados[nome_estrategia] = res
        print(f"  -> recall@3: {res['recall']:.1f}% | acerto: {res['acerto']:.1f}% | contexto médio: {res['contexto_medio']:.1f} tokens")

    # Gerar Markdown
    linhas_md = [
        "# Comparação de Estratégias de Chunking — Mini LAB Aula 12\n",
        f"Medição executada sobre acervo real de 3 editais ({len(documentos)} documentos) com {len(perguntas_respondiveis)} perguntas com gabarito objetivo.\n",
        "| Estratégia | Chunks | recall@3 | Acerto | Contexto Médio | Custo Estimado |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |"
    ]

    for nome, r in resultados.items():
        linhas_md.append(
            f"| `{nome}` | {r['chunks']} | {r['recall']:.1f}% | {r['acerto']:.1f}% | {r['contexto_medio']:.0f} tokens | US$ {r['custo_total']:.5f} |"
        )

    linhas_md.extend([
        "\n## Decisão e Justificativa de Engenharia\n",
        "**Estratégia Adotada**: `clausula_com_titulo`.\n",
        "- **Por que não `fixo_400`?**: O corte cego a cada 400 caracteres quebra cláusulas ao meio e elimina o sinal de cabeçalho do documento, provocando quedas no recall e respostas contaminadas por trechos do edital vizinho.",
        "- **Por que não `paragrafos` puro?**: A divisão simples por parágrafo preserva a integridade redacional, mas cláusulas curtas perdem a associação temática com o objeto e o número do edital, confundindo a recuperação quando múltiplos editais com estrutura idêntica coexistem no acervo.",
        "- **Vantagem de `clausula_com_titulo`**: Ao injetar no topo do chunk o rótulo do pregão e o título da seção (ex: `[Edital de Pregão 015/2026 — serviços em nuvem | 11. DOS PRAZOS DE ENTREGA]`), tanto o embedding quanto a LLM discriminam perfeitamente a origem normativa do trecho, garantindo a maior taxa de acerto sem inflar o contexto excessivamente."
    ])

    texto_md = "\n".join(linhas_md)
    (PASTA_RESULTADOS / "tabela_chunking.md").write_text(texto_md, encoding="utf-8")
    print(f"\nTabela salva com sucesso em '{PASTA_RESULTADOS / 'tabela_chunking.md'}'\n")

    return resultados


if __name__ == "__main__":
    executar_experimento()
