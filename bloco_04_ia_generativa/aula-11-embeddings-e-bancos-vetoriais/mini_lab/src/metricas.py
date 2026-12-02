"""Métricas sobre o ranking completo; documento ausente contribui com zero."""


def posicao_correta(ids: list[str], esperado: str) -> int | None:
    return ids.index(esperado) + 1 if esperado in ids else None


def calcular_metricas(posicoes: list[int | None]) -> dict:
    if not posicoes:
        raise ValueError("Não é possível medir uma bateria vazia.")
    if any(p is not None and (isinstance(p, bool) or not isinstance(p, int) or p < 1) for p in posicoes):
        raise ValueError("Posições devem ser inteiros positivos ou None.")
    return {
        "quantidade": len(posicoes),
        "acertos_top1": sum(p == 1 for p in posicoes),
        "acerto_top1": sum(p == 1 for p in posicoes) / len(posicoes),
        "mrr": sum(1 / p if p is not None else 0 for p in posicoes) / len(posicoes),
    }
