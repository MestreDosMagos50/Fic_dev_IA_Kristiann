# Aula 11 — Embeddings e Bancos Vetoriais

Bloco 04 — IA Generativa, curso FIC DEV IA. Material dos professores Dr. Benevid
Felix da Silva e Dr. Robson Gomes de Melo.

O foco desta entrega é o [Mini LAB](mini_lab/README.md): construir a recuperação
semântica de um acervo normativo, medir a posição dos resultados e comparar
`text-embedding-3-small` com `intfloat/multilingual-e5-small` executado em CPU.

## Conceitos aplicados

- Embeddings representam o contexto do parágrafo; o caso de teletrabalho testa
  dois documentos quase iguais, diferenciados pela modalidade e quantidade de dias.
- O ChromaDB persiste textos, vetores e metadados. A distância usada é cosseno;
  a similaridade registrada é `1 - distância`.
- Cada modelo tem uma coleção própria. Documentos e consultas usam o mesmo
  modelo; o E5 recebe `passage: ` nos documentos e `query: ` nas perguntas.
- Top-1 e MRR avaliam recuperação. A nona consulta testa uma citação numérica
  e compara o ranking vetorial com filtro estruturado por tipo, número e ano.
- A qualidade da recuperação antecede o RAG; este laboratório não gera respostas
  com LLM nem avalia fidelidade de uma resposta final.

## Estrutura

```text
aula-11-embeddings-e-bancos-vetoriais/
├── README.md
├── arquivos/aula11/                 # Apostila original
└── mini_lab/
    ├── README.md
    ├── .env.example
    ├── .gitignore
    ├── requirements.txt
    ├── dados/                      # 12 normas fictícias e 9 consultas com gabarito
    ├── src/                        # Indexação, comparação, métricas e testes
    ├── resultados/                 # JSON auditável e quadros Markdown
    ├── analise/                    # Recomendação e limites da medição
    └── chroma_db/                  # Gerado localmente e ignorado pelo Git
```

A [apostila](arquivos/aula11/Aula-11-Embeddings-Bancos-Vetoriais.docx.pdf)
foi copiada de `material/`, preservando o arquivo original.

## Referências de implementação

- [OpenAI: criação de embeddings](https://developers.openai.com/api/reference/python/resources/embeddings/methods/create).
- [Chroma: configuração de coleções e distância](https://docs.trychroma.com/docs/collections/configure).
- [Model Card do multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small),
  também conferido na cópia local em cache.
