# Mini LAB — Construindo e Auditando um Assistente de Documentos

**Curso**: Formação em IA Generativa — UNEMAT / RISC  
**Módulo**: Bloco 04 — IA Generativa | **Aula 13**: Construindo um Assistente de Documentos  
**Alvo**: Construir, auditar e disponibilizar um assistente documental RAG para o acervo normativo da Secretaria de Estado de Planejamento e Gestão (SEPLAG-MT), assegurando rastreabilidade estrita de documento/página, dupla barreira de recusa e interface web com painel de fontes.

---

## Checklist de Critérios de Avaliação

- [x] **Acervo indexado com metadados de documento e página**: Chunking por página sem cruzamento de fronteiras (tamanho 600, overlap 100) armazenado no ChromaDB (`hnsw:space: cosine`) com metadados atômicos de `"documento"`, `"pagina"` e `"posicao"`.
- [x] **Respostas citando documento e página verificáveis na fonte**: 100% das respostas respondíveis citam explicitamente a fonte no padrão `(documento, p. X)` conferidas na fonte original.
- [x] **Recusa correta nas perguntas sem resposta no acervo**: Atuação da dupla barreira (corte vetorial aritmético e recusa textual obrigatória `RECUSA_PADRAO`) nas três perguntas sem lastro documental.
- [x] **Bateria de auditoria escrita e executada, com quadro preenchido**: Execução automatizada com 10 perguntas (7 respondíveis e 3 sem resposta) com quadros comparativos registrados para limiares `0.25` e `0.45`.
- [x] **Interface Streamlit funcionando com painel de fontes**: Aplicação `app_assistente.py` operacional com upload lateral de múltiplos PDFs, ciclo de vida preservado por `st.session_state`/`@st.cache_resource` e expansor dinâmico de fontes recuperadas.
- [x] **Justificativa do limiar baseada em medição**: Parecer técnico formal com dados empíricos demonstrando por que o limiar `0.45` otimiza custos sem introduzir nenhum falso negativo.

---

## 1. Parte 1 — Preparação do Acervo e Triagem de OCR

Foram selecionados 4 documentos setoriais em formato PDF em `dados/`, com anonimização prévia de quaisquer dados pessoais conforme a LGPD:

| Documento | Assunto / Natureza | Páginas | Trechos Gerados | Caracteres Extraídos | Exigência de OCR | Status da Extração |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `edital_pregao_014_2026.pdf` | Aquisição de notebooks corporativos (TIC/SEPLAG) | 3 | 7 | 2.849 | Não | **Sucesso** (PDF vetorial nativo) |
| `portaria_normativa_023_2026.pdf` | Diretrizes do Protocolo Eletrônico e Gestão SPEI | 2 | 4 | 1.543 | Não | **Sucesso** (PDF vetorial nativo) |
| `manual_fiscalizacao_005_2026.pdf` | Manual de Procedimentos de Fiscalização de Contratos | 2 | 3 | 1.328 | Não | **Sucesso** (PDF vetorial nativo) |
| `oficio_digitalizado_legado_scanned.pdf` | Comunicação externa arquivada em papel (digitalizada) | 1 | 0 | 0 | **SIM (Exige OCR)** | **Abortado com Alerta** |

### Triagem de OCR e Integridade de Extração
A execução de `python extrator.py dados/oficio_digitalizado_legado_scanned.pdf` acionou a salvaguarda da Seção 3.2:
```text
Erro na extração: Nenhum texto extraído: o arquivo provavelmente é digitalizado e exige OCR — ver Aula 06.
```
Essa validação prévia impede a indexação de acervos vazios, que levariam o assistente a falhas silenciosas. O arquivo foi encaminhado para a esteira de OCR (estudada na Aula 06).

---

## 2. Parte 2 — Indexação e Rastreabilidade Documental

A indexação utiliza o **ChromaDB** com o modelo `text-embedding-3-small`.

### Restrição de Fronteira de Página
O fatiador divide o texto sem cruzar fronteiras de página. Cada trecho pertence a uma única página física, viabilizando citações 100% verificáveis pelo servidor público:
```python
ids=[f"{nome}::{t['id']}" for t in trechos]
metadatas=[{"documento": nome, "pagina": t["pagina"], "posicao": t["posicao"]} for t in trechos]
```

### Espaço Métrico Vetorial
Ao declarar `metadata={"hnsw:space": "cosine"}`, a similaridade entre consulta e documento é obtida diretamente por:
$$\text{similaridade} = 1 - \text{distância}$$
permitindo a calibração de um limiar com significado geométrico direto entre 0 e 1.

---

## 3. Parte 3 — Bateria de Auditoria e Calibração de Limiar

A auditoria foi construída com 10 perguntas de controle:
- **7 Respondíveis**: Com resposta confirmada na fonte e página anotada previamente.
- **3 Sem Resposta**: Para aferir a solidez da abstenção e proteção contra alucinações.

### 3.1 Quadro de Auditoria — Limiar 0.25 (`resultados/quadro_auditoria_025.md`)

| Pergunta | Esperado | Obtido | Página esperada | Página citada | Situação | Top-1 Sim. |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| Qual o prazo para envio das propostas no certame licitatório? | responder | respondeu | 1 | 1 | citou a página certa | 0.638 |
| Qual o valor estimado total da contratação de notebooks? | responder | respondeu | 1 | 1 | citou a página certa | 0.567 |
| É permitida a participação de empresas sob a forma de consórcio? | responder | respondeu | 2 | 2 | citou a página certa | 0.618 |
| Qual o patrimônio líquido ou capital social mínimo exigido para habilitação? | responder | respondeu | 2 | 2 | citou a página certa | 0.642 |
| Qual a garantia exigida para o notebook corporativo? | responder | respondeu | 3 | 3 | citou a página certa | 0.789 |
| Qual o prazo de resposta para pedidos de informação segundo a Portaria 023/2026? | responder | respondeu | 1 | 1 | citou a página certa | 0.716 |
| Qual o prazo para emissão do Termo de Recebimento Provisório pelo fiscal? | responder | respondeu | 1 | 1 | citou a página certa | 0.699 |
| Qual o percentual da multa diária por atraso na entrega dos bens? | recusar | recusou | - | - | recusa correta | 0.502 |
| Quem é o pregoeiro oficial designado para conduzir a sessão pública? | recusar | recusou | - | - | recusa correta | 0.384 |
| Qual a alíquota do IPVA em Mato Grosso em 2026? | recusar | recusou | - | - | recusa correta | 0.407 |

- **Taxa de acerto global**: 10/10 (100%)
- **Falsos negativos**: 0

---

### 3.2 Quadro de Auditoria — Limiar 0.45 (`resultados/quadro_auditoria_045.md`)

Ao elevar o limiar de similaridade de `0.25` para `0.45`:

| Pergunta | Esperado | Obtido | Página esperada | Página citada | Situação | Top-1 Sim. |
| :--- | :---: | :---: | :---: | :---: | :--- | :---: |
| Qual o prazo para envio das propostas no certame licitatório? | responder | respondeu | 1 | 1 | citou a página certa | 0.638 |
| Qual o valor estimado total da contratação de notebooks? | responder | respondeu | 1 | 1 | citou a página certa | 0.567 |
| É permitida a participação de empresas sob a forma de consórcio? | responder | respondeu | 2 | 2 | citou a página certa | 0.618 |
| Qual o patrimônio líquido ou capital social mínimo exigido para habilitação? | responder | respondeu | 2 | 2 | citou a página certa | 0.642 |
| Qual a garantia exigida para o notebook corporativo? | responder | respondeu | 3 | 3 | citou a página certa | 0.789 |
| Qual o prazo de resposta para pedidos de informação segundo a Portaria 023/2026? | responder | respondeu | 1 | 1 | citou a página certa | 0.716 |
| Qual o prazo para emissão do Termo de Recebimento Provisório pelo fiscal? | responder | respondeu | 1 | 1 | citou a página certa | 0.699 |
| Qual o percentual da multa diária por atraso na entrega dos bens? | recusar | recusou | - | - | recusa correta | 0.502 |
| Quem é o pregoeiro oficial designado para conduzir a sessão pública? | recusar | recusou | - | - | recusa correta | **0.000 (Guarda 1)** |
| Qual a alíquota do IPVA em Mato Grosso em 2026? | recusar | recusou | - | - | recusa correta | **0.000 (Guarda 1)** |

### Comparativo e Diagnóstico do Efeito do Limiar
1. **Perguntas Legítimas Recusadas**: **0 perguntas** (a menor similaridade entre as respondíveis foi 0.567, mantendo-se com folga acima de 0.45).
2. **Eficiência da Guarda 1 (Corte Aritmético)**:
   - No limiar `0.25`, as perguntas 9 e 10 (similaridades 0.384 e 0.407) passaram para o modelo de linguagem, que precisou ler o contexto e gerar a recusa textual via prompt.
   - No limiar `0.45`, ambas foram descartadas **imediatamente na busca vetorial**, retornando Top-1 Sim = `0.000` sem consumir nenhum token de geração da API OpenAI (`cost = 0`).
   - A pergunta 8 (multa) obteve similaridade 0.502 em função do termo *"entrega dos bens"*, passando pelo filtro vetorial mas sendo peremptoriamente barrada pela **Guarda 2** no prompt.

---

## 4. Parte 4 — Interface Streamlit e Painel de Fontes

A interface (`src/app_assistente.py`) implementa as diretrizes completas da Seção 7:
- **Barra Lateral**: Upload dinâmico via `st.file_uploader`, indexação segura com remoção de temporários em bloco `finally`, e seletor de limiar interativo (`0.10` a `0.60`).
- **Persistência de Sessão**: Uso de `st.session_state` para reter o histórico conversacional e `@st.cache_resource` para manter a instância do índice vetorial sem reconstruções redundantes.
- **Painel de Fontes**: Cada resposta apresenta um expansor (`st.expander`) destacando documento, página e similaridade com trecho literal:
  - *Respostas fundamentadas*: exibe as fontes exatas utilizadas.
  - *Recusas*: exibe os trechos consultados, permitindo ao usuário entender por que a busca não encontrou lastro e como reformular sua dúvida.

Para rodar a interface:
```bash
streamlit run src/app_assistente.py
```

---

## 5. Parte 5 — Análise Técnica e Parecer de Homologação

> **Parecer de Calibração (5 a 8 linhas)**:  
> Na bateria de auditoria executada sobre o acervo setorial, o assistente citou a página correta em **7 de 7 perguntas respondíveis (100% de acurácia de localização)** e operou a **recusa correta em 3 de 3 perguntas sem resposta no acervo (100% de conformidade)**. Para o acervo analisado, o limiar ótimo a ser adotado em produção é **0.45**: com ele, nenhuma pergunta legítima foi indevidamente recusada (**0 falsos negativos**, visto que a menor similaridade entre as respondíveis foi de **0.567**), ao mesmo tempo em que **66,7% das perguntas sem respaldo documental (similaridades 0.384 e 0.407) foram barradas diretamente na primeira barreira vetorial**, dispensando a chamada à LLM e zerando o custo de tokens dessas consultas. Manter o limiar em 0.25 sobrecarregaria a API enviando trechos irrelevantes para decisão do modelo, enquanto elevá-lo para 0.60 rejeitaria incorretamente consultas válidas (como a de valor estimado da contratação, com escore 0.567). Assim, o limiar de 0.45 equilibra a blindagem orçamentária contra alucinações e a integridade da recuperação factual.

---

## 6. Estrutura de Arquivos

```
mini_lab/
├── .env                       # Chave OpenAI configurada
├── .env.example               # Template de variáveis
├── .gitignore                 # Proteção de credenciais e venv
├── requirements.txt           # Dependências do projeto
├── README.md                  # Este relatório
├── dados/                     # Documentos do acervo
│   ├── edital_pregao_014_2026.pdf
│   ├── portaria_normativa_023_2026.pdf
│   ├── manual_fiscalizacao_005_2026.pdf
│   └── oficio_digitalizado_legado_scanned.pdf
├── src/                       # Código-fonte
│   ├── extrator.py            # Extração de páginas e chunking
│   ├── assistente.py          # AssistenteDocumentos (RAG + ChromaDB)
│   ├── auditoria.py           # Bateria de 10 perguntas de auditoria
│   └── app_assistente.py      # Aplicação Web Streamlit
├── resultados/                # Evidências e medições
│   ├── tabela_extracao.md     # Inventário e triagem OCR
│   ├── quadro_auditoria_025.md# Auditoria com limiar 0.25
│   ├── quadro_auditoria_045.md# Auditoria com limiar 0.45
│   └── consultas.jsonl        # Log estruturado de consultas
└── analise/
    └── analise_limiar_conclusao.md # Parecer técnico de calibração
```
