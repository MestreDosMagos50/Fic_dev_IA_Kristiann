"""Dois espaços vetoriais separados, com geração explícita e sem fallback."""

import os

MODELO_OPENAI = "text-embedding-3-small"
MODELO_LOCAL = "intfloat/multilingual-e5-small"


def prefixar_e5(textos: list[str], consulta: bool) -> list[str]:
    prefixo = "query: " if consulta else "passage: "
    return [prefixo + texto for texto in textos]


class EmbeddingsOpenAI:
    nome = MODELO_OPENAI
    dimensoes = 1536

    def __init__(self):
        from openai import OpenAI

        self.cliente = OpenAI(api_key=os.environ["OPENAI_API_KEY"], timeout=60, max_retries=1)
        self.tokens = 0

    def gerar(self, textos: list[str], consulta: bool = False) -> list[list[float]]:
        resposta = self.cliente.embeddings.create(
            model=self.nome, input=textos, dimensions=self.dimensoes, encoding_format="float"
        )
        self.tokens += resposta.usage.total_tokens
        return [item.embedding for item in sorted(resposta.data, key=lambda item: item.index)]


class EmbeddingsLocal:
    nome = MODELO_LOCAL
    dimensoes = 384

    def __init__(self, offline: bool = False):
        import torch
        from sentence_transformers import SentenceTransformer

        # CPU fixa para facilitar a comparação de execuções nesta máquina.
        torch.set_num_threads(min(4, os.cpu_count() or 1))
        self.modelo = SentenceTransformer(self.nome, device="cpu", local_files_only=offline)
        self.tokens = None  # Execução local não tem tokens faturados por API.

    def gerar(self, textos: list[str], consulta: bool = False) -> list[list[float]]:
        entradas = prefixar_e5(textos, consulta)
        # Impede truncamento silencioso se o acervo for substituído.
        for entrada in entradas:
            tokens = self.modelo.tokenizer(entrada, truncation=False)["input_ids"]
            if len(tokens) > self.modelo.max_seq_length:
                raise ValueError("Trecho excede o limite do E5; preserve o contexto ao fatiar.")
        return self.modelo.encode(
            entradas, normalize_embeddings=True, batch_size=12, show_progress_bar=False
        ).tolist()
