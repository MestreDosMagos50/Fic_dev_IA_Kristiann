# Aula 12 — Introdução ao RAG (Retrieval-Augmented Generation)

Bloco 04 — IA Generativa, curso Formação em IA (UNEMAT / RISC).  
Material dos professores: Dr. Benevid Felix da Silva e Dr. Robson Gomes de Melo.

O foco principal desta aula é a implementação e homologação do [Mini LAB](mini_lab/README.md): construir um assistente de consulta para um acervo normativo próprio, com medição da qualidade da recuperação e da geração, calibração empírica de limiares de similaridade e aplicação de abstenção controlada com três guardas antes de declará-lo pronto para o serviço público.

---

## Conceitos Centrais Aplicados

1. **Arquitetura RAG em Quatro Etapas**:
   - **Divisão (Chunking)**: Fatiamento em trechos recuperáveis. Ponto crítico do pipeline cuja falha não é corrigível a jusante.
   - **Vetorização**: Conversão dos trechos em embeddings normalizados (`text-embedding-3-small`).
   - **Recuperação**: Busca dos $k$ trechos mais próximos via similaridade de cosseno.
   - **Geração**: Redação da resposta pelo LLM (`gpt-5.6-luna`), estritamente condicionada aos trechos recuperados.

2. **Por que RAG mesmo com janelas longas de 1M+ tokens?**:
   - **Custo**: Consultar um edital repetidas vezes no prompt inteiro multiplica o custo em até vinte vezes frente a um contexto enxuto de 350–400 tokens por consulta.
   - **Escala**: Um documento cabe em contexto longo, mas um acervo com anos de processos administrativos não cabe em nenhuma janela.
   - **Atualização Incremental**: Retificações e aditivos exigem apenas reindexar os blocos modificados em segundos.
   - **Rastreabilidade e Auditoria**: O trecho recuperado é um registro objetivo e gravável em log, essencial para fundamentar atos administrativos.

3. **As Três Falhas Típicas e seus Detectores**:
   - **Falha 1 (Recuperação traz o trecho errado)**: Revelada pela margem estreita entre o 1º e o 3º trecho recuperado e por conjunto com trecho-gabarito.
   - **Falha 2 (Modelo responde sem contexto suficiente)**: Revelada por perguntas sem resposta e ausência de fórmula fixa de recusa.
   - **Falha 3 (A citação não sustenta a afirmação)**: Revelada pelo detector determinístico de **ancoragem numérica** (`ancoragem`), que identifica cifras e percentuais na resposta inexistentes no contexto.

4. **As Três Guardas de Proteção**:
   - **Guarda 1 (Limiar de Similaridade)**: Filtro inicial que recusa chamadas à API quando a similaridade do Top-1 fica abaixo do corte calibrado (`0.50`).
   - **Guarda 2 (Contrato de Saída)**: Prompt com cláusulas invioláveis que proíbem deduções e exigem a fórmula padronizada `NÃO ENCONTRADO`.
   - **Guarda 3 (Verificação de Ancoragem)**: Filtro determinístico pós-geração que anula a resposta e emite a recusa padrão se houver qualquer número órfão.

---

## Estrutura da Pasta

```text
aula-12-introducao-ao-rag/
├── README.md                          # Este documento explicativo
├── arquivos/
│   └── aula12/                        # Acervo de editais de referência
│       ├── edital_pregao_008_2026.txt
│       ├── edital_pregao_012_2026.txt
│       └── edital_pregao_015_2026.txt
├── exemplos/                          # Exemplos demonstrativos da apostila (01 a 07)
│   ├── exemplo01.py                   # Pipeline RAG mínimo em memória
│   ├── exemplo02.py                   # Cinco estratégias de chunking
│   ├── exemplo03.py                   # Experimento de chunking com recall@3
│   ├── exemplo04.py                   # Provocação e detectores das três falhas
│   ├── exemplo05.py                   # Implementação das três guardas defensivas
│   ├── exemplo06.py                   # Recuperação híbrida (BM25 + vetorial com RRF)
│   ├── exemplo07.py                   # Avaliação com juiz automático e JSON Schema
│   └── perguntas_edital.json          # Banco de perguntas de referência da aula
└── mini_lab/                          # Atividade prática homologada
    ├── README.md                      # Relatório completo do laboratório
    ├── requirements.txt               # Dependências do mini lab
    ├── .env.example                   # Modelo de variáveis de ambiente
    ├── dados/                         # Acervo com 3 editais e 14 perguntas
    ├── src/                           # Código dos experimentos e pipelines
    ├── resultados/                    # Tabelas Markdown e métricas em JSON
    └── analise/                       # Classificação de falhas e parecer para despacho
```

---

## Destaques dos Resultados Medidos no Mini LAB

1. **Chunking Vencedor**: A estratégia `clausula_com_titulo` atingiu **100% de recall@3** e **100% de acerto**, contra 60% de acerto da divisão por parágrafos simples e 60% de recall do corte fixo cego.
2. **Abstenção Confiável**: Todas as **4 perguntas sem resposta** foram convertidas em recusas padronizadas no formato contratado `NÃO ENCONTRADO`, eliminando respostas prolixas em texto livre.
3. **Eliminação de Números Sem Lastro**: O pipeline protegido reduziu as respostas com números inventados/calculados de **2 para 0**.
4. **Parecer Administrativo**: Definidas as condições formais de auditabilidade e conferência humana sob as quais o RAG pode subsidiar despachos processuais da Administração Pública.
