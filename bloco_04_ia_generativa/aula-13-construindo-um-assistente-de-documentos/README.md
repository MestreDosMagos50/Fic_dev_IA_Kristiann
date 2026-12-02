# Aula 13 — Construindo um Assistente de Documentos

Bloco 04 — IA Generativa, curso Formação em IA (UNEMAT / RISC).  
Material dos professores: Dr. Benevid Felix da Silva e Dr. Robson Gomes de Melo.

O foco central desta aula é a implementação e homologação do [Mini LAB](mini_lab/README.md): construir um assistente de documentos RAG para o serviço público capaz de responder a consultas sobre editais, contratos e portarias normativas com estrita rastreabilidade de documento e página, dupla barreira de recusa para perguntas sem lastro, auditoria automatizada e interface web em Streamlit com painel de fontes.

---

## Conceitos Centrais da Aula

1. **Do Pipeline ao Serviço Real**:
   - Transição de textos em strings no código para arquivos PDF reais de órgãos públicos.
   - Preservação da página física de origem de cada trecho para viabilizar conferência imediata pelo servidor.

2. **Extração com PyMuPDF e Triagem de OCR**:
   - Extração página a página via `pymupdf.open()`.
   - Detecção antecipada de documentos digitalizados sem texto, emitindo alerta para a esteira de OCR (estudada na Aula 06).

3. **Divisão em Trechos sem Cruzar Fronteiras de Página**:
   - Fatiamento com restrição de fronteira: cada trecho pertence a uma única página (`p1_t0`, `p2_t3`).
   - Evita ambiguidades de citação e preserva o contexto exato do documento original.

4. **Indexação Vetorial Rastreável no ChromaDB**:
   - Modelo de embedding: `text-embedding-3-small`.
   - Espaço métrico de cosseno: `metadata={"hnsw:space": "cosine"}`, permitindo obter a similaridade direta por $\text{similaridade} = 1 - \text{distância}$.
   - Armazenamento atômico de metadados: `{"documento": nome, "pagina": num, "posicao": pos}`.

5. **As Duas Barreiras contra a Resposta Inventada (Alucinação)**:
   - **1ª Barreira (Aritmética)**: Filtro de similaridade vetorial pré-chamada LLM. Se nenhum trecho atingir o limiar (ex: `0.45`), o sistema aborta a consulta imediatamente sem chamar a API, poupando custo de tokens.
   - **2ª Barreira (Prompt Estrito)**: Prompt com proibição taxativa de deduções ou conhecimentos externos e imposição da fórmula exata `RECUSA_PADRAO`.

6. **Interface Interativa com Streamlit**:
   - Gerenciamento de ciclo de vida com `st.session_state` e `@st.cache_resource`.
   - Upload de múltiplos PDFs na barra lateral.
   - Painel de Fontes expansível em cada resposta com documento, página e similaridade.

7. **Interoperabilidade de Provedores**:
   - O acervo indexado e as regras de negócio são o ativo duradouro do órgão. O modelo gerador é substituível (OpenAI, Groq, Claude, Gemini).

---

## Estrutura da Pasta

```text
aula-13-construindo-um-assistente-de-documentos/
├── README.md                          # Este documento explicativo
├── arquivos/
│   └── aula13/                        # Arquivos e scripts distribuídos
│       ├── edital_exemplo.pdf
│       ├── exemplo01.py
│       ├── exemplo02.py
│       └── app_assistente.py
├── exemplos/                          # Códigos demonstrativos da aula
│   ├── criar_pdf_teste.py             # Gerador do acervo de teste em PDF
│   ├── edital_exemplo.pdf             # PDF de referência da aula (3 páginas)
│   ├── exemplo01.py                   # Extração e divisão sem cruzar páginas
│   ├── exemplo02.py                   # AssistenteDocumentos completo
│   ├── exemplo03.py                   # Bateria de auditoria de 10 perguntas
│   ├── exemplo04.py                   # Troca de provedor sem reconstruir índice
│   └── app_assistente.py              # Interface Streamlit
└── mini_lab/                          # Atividade prática homologada
    ├── README.md                      # Relatório completo do mini lab
    ├── requirements.txt               # Dependências do projeto
    ├── .env.example                   # Template de variáveis de ambiente
    ├── .gitignore                     # Proteção de credenciais e venv
    ├── dados/                         # Acervo setorial com 4 PDFs
    │   ├── edital_pregao_014_2026.pdf
    │   ├── portaria_normativa_023_2026.pdf
    │   ├── manual_fiscalizacao_005_2026.pdf
    │   └── oficio_digitalizado_legado_scanned.pdf
    ├── src/                           # Código-fonte
    │   ├── extrator.py
    │   ├── assistente.py
    │   ├── auditoria.py
    │   └── app_assistente.py
    ├── resultados/                    # Evidências e quadros de auditoria
    │   ├── tabela_extracao.md
    │   ├── quadro_auditoria_025.md
    │   ├── quadro_auditoria_045.md
    │   └── consultas.jsonl
    └── analise/
        └── analise_limiar_conclusao.md# Parecer técnico de calibração
```

---

## Como Executar

### 1. Instalação e Ativação do Ambiente
```bash
# Ativar o ambiente virtual
source mini_lab/.venv/bin/activate

# Instalar dependências se necessário
pip install -r mini_lab/requirements.txt
```

### 2. Configurar a Chave da OpenAI
Crie o arquivo `mini_lab/.env`:
```ini
OPENAI_API_KEY=sk-proj-...
```

### 3. Executar a Extração e Triagem
```bash
python exemplos/exemplo01.py mini_lab/dados/edital_pregao_014_2026.pdf
```

### 4. Executar a Bateria de Auditoria
```bash
# Execução com limiar padrão 0.25
python exemplos/exemplo03.py --limiar 0.25

# Execução com limiar calibrado 0.45
python exemplos/exemplo03.py --limiar 0.45
```

### 5. Iniciar a Interface Streamlit
```bash
streamlit run mini_lab/src/app_assistente.py
```
Acesse no navegador: `http://localhost:8501`.
