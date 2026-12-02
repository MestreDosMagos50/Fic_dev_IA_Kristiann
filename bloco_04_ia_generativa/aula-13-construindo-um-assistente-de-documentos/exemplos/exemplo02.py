# ============================================================
# Aula 13 – Construindo um Assistente de Documentos
# Exemplo 02: Assistente de Documentos RAG com Citação Rastreável e Dupla Barreira de Recusa
# ============================================================
"""Implementa a classe AssistenteDocumentos com ChromaDB e OpenAI.

Inclui:
- Indexação preservando metadados de documento e página (hnsw:space: cosine)
- 1ª Barreira: Corte por limiar de similaridade vetorial (1 - distância)
- 2ª Barreira: Instrução explícita de recusa no prompt caso a informação falte
- Registro de auditoria em consultas.jsonl
"""

import datetime
import json
import os
import pathlib
import sys
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from openai import OpenAI

# Tenta importar as funções de extração locais ou do módulo
try:
    from extrator import extrair_paginas, dividir_em_trechos
except ImportError:
    from exemplo01 import extrair_paginas, dividir_em_trechos

# Carrega variáveis de ambiente
PASTA = pathlib.Path(__file__).parent
load_dotenv(PASTA / ".env")
load_dotenv(PASTA.parent / ".env")
load_dotenv(PASTA.parent / "mini_lab" / ".env")
load_dotenv(PASTA.parent.parent / ".env")

MODELO_EMBEDDING = "text-embedding-3-small"
MODELO_LLM = "gpt-5.6-luna"

INSTRUCAO_SISTEMA = (
    "Você é um assistente de documentos jurídicos e administrativos rigorosamente fundamentado. "
    "Sua função é responder perguntas estritamente com base nos trechos fornecidos, citando documento e página."
)

RECUSA_PADRAO = (
    "Não encontrei essa informação nos documentos carregados.\n"
    "Verifique se o documento correto foi enviado ou reformule a pergunta."
)


class AssistenteDocumentos:
    def __init__(
        self,
        colecao_nome: str = "acervo",
        modelo: str = MODELO_LLM,
        limiar: float = 0.25,
        top_k: int = 4,
        cliente: OpenAI = None,
        parametros_geracao: dict = None,
        arquivo_log: str = "consultas.jsonl",
    ):
        self.modelo = modelo
        self.limiar = limiar
        self.top_k = top_k
        self.parametros_geracao = parametros_geracao or {
            "max_completion_tokens": 2000,
            "reasoning_effort": "low",
        }
        self.arquivo_log = arquivo_log

        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key and not cliente:
            raise ValueError("OPENAI_API_KEY não configurada no ambiente nem em .env")

        self.client = cliente or OpenAI(api_key=api_key)

        # ChromaDB em memória com cálculo de similaridade de cosseno (distância de 0 a 2)
        self.chroma = chromadb.EphemeralClient()
        self.embedding_fn = embedding_functions.OpenAIEmbeddingFunction(
            api_key=api_key,
            model_name=MODELO_EMBEDDING,
        )
        self.colecao = self.chroma.get_or_create_collection(
            name=colecao_nome,
            embedding_function=self.embedding_fn,
            metadata={"hnsw:space": "cosine"},  # similaridade = 1 - distância
        )
        self.acervo_documentos = []

    def carregar_documento(self, caminho_pdf: str, nome_documento: str = None) -> dict:
        """Extrai texto do PDF, divide em trechos e indexa com metadados."""
        nome = nome_documento or pathlib.Path(caminho_pdf).name
        paginas = extrair_paginas(caminho_pdf)
        trechos = dividir_em_trechos(paginas)

        if not trechos:
            raise ValueError(f"O documento {nome} não gerou nenhum trecho de texto.")

        self.colecao.add(
            documents=[t["texto"] for t in trechos],
            metadatas=[
                {
                    "documento": nome,
                    "pagina": t["pagina"],
                    "posicao": t["posicao"],
                }
                for t in trechos
            ],
            ids=[f"{nome}::{t['id']}" for t in trechos],
        )

        info = {
            "documento": nome,
            "total_paginas": len(paginas),
            "total_trechos": len(trechos),
        }
        self.acervo_documentos.append(info)
        return info

    def buscar_trechos(self, pergunta: str) -> list[dict]:
        """Recupera trechos mais similares e filtra pelo limiar."""
        res = self.colecao.query(
            query_texts=[pergunta],
            n_results=self.top_k,
        )

        trechos = []
        if not res or not res["documents"] or not res["documents"][0]:
            return trechos

        docs = res["documents"][0]
        metas = res["metadatas"][0]
        distances = res["distances"][0]
        ids = res["ids"][0]

        for d, m, dist, tid in zip(docs, metas, distances, ids):
            # Com hnsw:space cosine, distância varia de 0 a 2. Similaridade = 1 - distância
            similaridade = round(1.0 - float(dist), 3)
            if similaridade >= self.limiar:
                trechos.append({
                    "id": tid,
                    "texto": d,
                    "documento": m["documento"],
                    "pagina": m["pagina"],
                    "posicao": m["posicao"],
                    "similaridade": similaridade,
                })

        return trechos

    def perguntar(self, pergunta: str) -> dict:
        """Executa a consulta com as duas barreiras de segurança."""
        # 1ª Barreira: Similaridade vetorial mínima (aritmética, sem chamar LLM)
        trechos = self.buscar_trechos(pergunta)
        if not trechos:
            return self._registrar({
                "pergunta": pergunta,
                "resposta": RECUSA_PADRAO,
                "fundamentada": False,
                "motivo": "nenhum trecho acima da similaridade mínima",
                "fontes": [],
                "modelo": None,
            })

        # Montagem do bloco de contexto rastreável
        contexto = "\n\n".join([
            f"--- Documento: {t['documento']} | Página: {t['pagina']} | Trecho {t['id']} ---\n{t['texto']}"
            for t in trechos
        ])

        # 2ª Barreira: Prompt restrito com fórmula obrigatória de recusa
        prompt = f"""Responda à pergunta usando SOMENTE os trechos abaixo.

REGRAS OBRIGATÓRIAS
1. Cite a origem de cada informação no formato (documento, p. X).
2. Se os trechos não contiverem a resposta, escreva exatamente:
"{RECUSA_PADRAO}"
3. Não use conhecimento externo ao documento, ainda que você o possua.
4. Não deduza valores, prazos ou obrigações que não estejam escritos.

TRECHOS RECUPERADOS:
{contexto}

PERGUNTA: {pergunta}
"""

        params = dict(self.parametros_geracao)
        resposta_api = self.client.chat.completions.create(
            model=self.modelo,
            messages=[
                {"role": "system", "content": INSTRUCAO_SISTEMA},
                {"role": "user", "content": prompt},
            ],
            **params,
        )

        escolha = resposta_api.choices[0]
        if escolha.finish_reason != "stop":
            raise RuntimeError(
                f"Resposta truncada (finish_reason={escolha.finish_reason}). "
                "Aumente max_completion_tokens ou reduza reasoning_effort."
            )

        resposta_texto = (escolha.message.content or "").strip()

        # Verifica se o modelo acionou a recusa padrão
        eh_recusa = (
            "Não encontrei essa informação" in resposta_texto
            or RECUSA_PADRAO in resposta_texto
        )

        return self._registrar({
            "pergunta": pergunta,
            "resposta": resposta_texto,
            "fundamentada": not eh_recusa,
            "motivo": "recusa pelo modelo (informação ausente nos trechos)" if eh_recusa else "resposta fundamentada",
            "fontes": trechos,
            "modelo": self.modelo,
        })

    def _registrar(self, resultado: dict) -> dict:
        """Grava log de auditoria da consulta."""
        registro = {
            "timestamp": datetime.datetime.now().isoformat(),
            **resultado,
        }
        try:
            with open(self.arquivo_log, "a", encoding="utf-8") as f:
                f.write(json.dumps(registro, ensure_ascii=False) + "\n")
        except Exception:
            pass
        return resultado


def main():
    if len(sys.argv) < 2:
        print("Uso: python exemplo02.py <arquivo.pdf>")
        sys.exit(1)

    caminho = sys.argv[1]
    assistente = AssistenteDocumentos()
    info = assistente.carregar_documento(caminho)
    print(f"Indexado: {info['documento']} — {info['total_trechos']} trechos de {info['total_paginas']} páginas\n")

    perguntas = [
        "Qual o prazo para envio das propostas?",
        "Qual o percentual da multa por atraso na entrega?",
    ]

    for p in perguntas:
        print(f"Pergunta: {p}")
        res = assistente.perguntar(p)
        print(f"Resposta: {res['resposta']}")
        print("Fontes:")
        for f in res.get("fontes", []):
            print(f"- {f['documento']}, p. {f['pagina']} (similaridade {f['similaridade']}): {f['texto'][:60]}...")
        print()


if __name__ == "__main__":
    main()
