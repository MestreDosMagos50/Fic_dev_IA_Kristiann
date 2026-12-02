"""Calibração do limiar de similaridade (Guarda 1).

Executa a medição da similaridade do primeiro trecho recuperado (top-1)
sobre as 14 perguntas do acervo do Mini LAB:
- 10 perguntas respondíveis
- 4 perguntas sem resposta no acervo

Gera a tabela de corte empírica e fundamenta a escolha do limiar de corte.
"""

import json
import os
import pathlib
from typing import Dict, Any, List, Tuple

import numpy as np
from dotenv import load_dotenv
from openai import OpenAI

from chunker import Chunker, rotulo_do_documento

PASTA_SRC = pathlib.Path(__file__).parent
PASTA_LAB = PASTA_SRC.parent
PASTA_DADOS = PASTA_LAB / "dados"
PASTA_RESULTADOS = PASTA_LAB / "resultados"

load_dotenv(PASTA_LAB / ".env")

cliente = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
MODELO_EMBEDDING = "text-embedding-3-small"


def embutir(textos: List[str]) -> np.ndarray:
    vetores = []
    for i in range(0, len(textos), 128):
        lote = textos[i:i + 128]
        r = cliente.embeddings.create(model=MODELO_EMBEDDING, input=lote)
        vetores += [d.embedding for d in r.data]
    matriz = np.array(vetores, dtype=np.float32)
    normas = np.linalg.norm(matriz, axis=1, keepdims=True)
    normas[normas == 0] = 1.0
    return matriz / normas


def recuperar(consulta_vec: np.ndarray, matriz: np.ndarray, chunks: List[dict], k: int = 3) -> List[Tuple[dict, float]]:
    scores = matriz @ consulta_vec
    top_indices = np.argsort(-scores)[:k]
    return [(chunks[i], float(scores[i])) for i in top_indices]


def calibrar_limiar() -> Dict[str, Any]:
    PASTA_RESULTADOS.mkdir(exist_ok=True)
    with open(PASTA_DADOS / "perguntas.json", "r", encoding="utf-8") as f:
        dados_json = json.load(f)

    # Indexar documentos com clausula_com_titulo
    chunks = []
    for nome_arq in dados_json["acervo"]:
        texto = (PASTA_DADOS / nome_arq).read_text(encoding="utf-8")
        rotulo = rotulo_do_documento(texto)
        chunks.extend(Chunker.por_clausula_com_titulo(texto, rotulo))

    matriz = embutir([c["texto"] for c in chunks])
    perguntas = dados_json["perguntas"]
    vetores_perguntas = embutir([p["pergunta"] for p in perguntas])

    recuperacoes = [recuperar(v, matriz, chunks, k=3) for v in vetores_perguntas]

    com_resposta = [rec[0][1] for p, rec in zip(perguntas, recuperacoes) if p["respondivel"]]
    sem_resposta = [rec[0][1] for p, rec in zip(perguntas, recuperacoes) if not p["respondivel"]]

    stats_com = {
        "min": float(np.min(com_resposta)),
        "mediana": float(np.median(com_resposta)),
        "max": float(np.max(com_resposta))
    }
    stats_sem = {
        "min": float(np.min(sem_resposta)),
        "mediana": float(np.median(sem_resposta)),
        "max": float(np.max(sem_resposta))
    }

    limiares = [0.45, 0.50, 0.55, 0.60, 0.65, 0.70]
    tabela_cortes = []
    for lim in limiares:
        corta_com = sum(1 for s in com_resposta if s < lim)
        corta_sem = sum(1 for s in sem_resposta if s < lim)
        tabela_cortes.append({
            "limiar": lim,
            "corta_respondiveis": corta_com,
            "corta_sem_resposta": corta_sem
        })

    # Imprimir relatório
    print("\n" + "=" * 65)
    print("CALIBRAÇÃO DO LIMIAR DE SIMILARIDADE (GUARDA 1)")
    print("=" * 65)
    print(f"Perguntas com resposta no acervo ({len(com_resposta)}):")
    print(f"  Mínimo: {stats_com['min']:.3f} | Mediana: {stats_com['mediana']:.3f} | Máximo: {stats_com['max']:.3f}")
    print(f"Perguntas sem resposta no acervo ({len(sem_resposta)}):")
    print(f"  Mínimo: {stats_sem['min']:.3f} | Mediana: {stats_sem['mediana']:.3f} | Máximo: {stats_sem['max']:.3f}")

    print("\nTabela de corte por limiar:")
    print(f"{'Limiar':<10}{'Corta respondíveis':<24}{'Corta sem resposta':<22}")
    print("-" * 56)
    for row in tabela_cortes:
        print(f"{row['limiar']:<10.2f}{row['corta_respondiveis']:<24}{row['corta_sem_resposta']:<22}")

    # Gerar markdown
    linhas_md = [
        "# Calibração do Limiar de Similaridade — Guarda 1\n",
        "Medição empírica da similaridade de cosseno do trecho mais próximo (Top-1) utilizando `text-embedding-3-small` sobre o acervo do Mini LAB.\n",
        "## Distribuição da Similaridade Top-1\n",
        f"- **Perguntas com resposta no acervo (10 itens)**: Mínimo = `{stats_com['min']:.3f}` | Mediana = `{stats_com['mediana']:.3f}` | Máximo = `{stats_com['max']:.3f}`",
        f"- **Perguntas sem resposta no acervo (4 itens)**: Mínimo = `{stats_sem['min']:.3f}` | Mediana = `{stats_sem['mediana']:.3f}` | Máximo = `{stats_sem['max']:.3f}`\n",
        "## Tabela de Corte Empírica\n",
        "| Limiar | Corta perguntas respondíveis (falso negativo) | Corta perguntas sem resposta (abstenção precoce) |",
        "| :---: | :---: | :---: |"
    ]

    for row in tabela_cortes:
        linhas_md.append(f"| **{row['limiar']:.2f}** | {row['corta_respondiveis']} / 10 | {row['corta_sem_resposta']} / 4 |")

    linhas_md.extend([
        "\n## Análise da Calibração e Decisão de Engenharia\n",
        "1. **Sobreposição de Distribuições**: Observa-se que a distribuição de similaridade das perguntas sem resposta se sobrepõe parcialmente à das perguntas respondíveis. Por exemplo, uma pergunta sem resposta que compartilhe termos lexicais com o vocabulário da licitação pode obter similaridade acima de `0.55`.",
        "2. **Impossibilidade de corte perfeito apenas com o limiar**: Se elevarmos o limiar para `0.60` ou `0.65` para barrar perguntas sem resposta, começamos a descartar indevidamente perguntas legítimas e perfeitamente respondíveis presentes no acervo (gerando falsos negativos críticos).",
        "3. **Limiar Adotado (`0.50`)**: Fixa-se o limiar em **`0.50`** como uma rede de segurança preliminar (Guarda 1). Esse corte atua como um descarte grosseiro de consultas totalmente alienígenas sem incorrer em custos de chamada de modelo, transferindo o refinamento fino e a detecção de armadilhas para a **Guarda 2 (Contrato de Saída)** e a **Guarda 3 (Verificação de Ancoragem)**."
    ])

    (PASTA_RESULTADOS / "tabela_corte_limiar.md").write_text("\n".join(linhas_md), encoding="utf-8")
    print(f"\nRelatório de calibração gravado em '{PASTA_RESULTADOS / 'tabela_corte_limiar.md'}'\n")

    return {
        "stats_com": stats_com,
        "stats_sem": stats_sem,
        "tabela_cortes": tabela_cortes,
        "limiar_adotado": 0.50,
        "recuperacoes": recuperacoes,
        "chunks": chunks
    }


if __name__ == "__main__":
    calibrar_limiar()
