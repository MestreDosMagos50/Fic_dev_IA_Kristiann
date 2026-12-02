"""Chroma persistente com distância de cosseno e filtro estruturado."""

from pathlib import Path

from dados import assinatura


def abrir_colecao(pasta: Path, acervo: list[dict], modelo: str, dimensoes: int):
    import chromadb
    from chromadb.config import Settings

    identidade = {"acervo": acervo, "modelo": modelo, "dimensoes": dimensoes,
                  "metrica": "cosine", "prefixos_e5": "query/passage-v1"}
    nome = "normas_" + assinatura(identidade)[:24]
    cliente = chromadb.PersistentClient(
        path=str(pasta), settings=Settings(anonymized_telemetry=False)
    )
    return cliente.get_or_create_collection(
        name=nome, embedding_function=None,
        configuration={"hnsw": {"space": "cosine"}},
        metadata={"modelo": modelo, "dimensoes": dimensoes, "acervo_sha256": assinatura(acervo)},
    )


def indexar(colecao, acervo: list[dict], vetores: list[list[float]]) -> None:
    colecao.upsert(
        ids=[n["id"] for n in acervo],
        documents=[n["texto"] for n in acervo],
        metadatas=[{k: n[k] for k in ("tipo", "numero", "ano", "assunto")} for n in acervo],
        embeddings=vetores,
    )


def buscar(colecao, vetor: list[float]) -> list[dict]:
    # Recupera todos os 12: MRR completo, sem confundir ausência no top-3 com falha total.
    resposta = colecao.query(
        query_embeddings=[vetor], n_results=colecao.count(),
        include=["documents", "metadatas", "distances"],
    )
    return [
        {"id": doc_id, "similaridade": 1 - distancia, "texto": texto, "metadados": meta}
        for doc_id, distancia, texto, meta in zip(
            resposta["ids"][0], resposta["distances"][0],
            resposta["documents"][0], resposta["metadatas"][0], strict=True,
        )
    ]


def buscar_por_numero(colecao, filtro: dict) -> list[str]:
    # Combinação exige $and explícito; tipo+número+ano evitam colisões entre normas.
    resposta = colecao.get(where={"$and": [{k: v} for k, v in filtro.items()]})
    return resposta["ids"]
