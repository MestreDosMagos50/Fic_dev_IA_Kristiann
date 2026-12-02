# Tabela de Extração e Triagem do Acervo Documental

**Curso**: Formação em IA Generativa — UNEMAT / RISC  
**Módulo**: Bloco 04 — IA Generativa | **Aula 13**: Construindo um Assistente de Documentos  
**Etapa**: Parte 1 — Preparação do Acervo (Critério 1)

---

## 1. Inventário de Documentos do Setor (SEPLAG-MT)

Para a composição do acervo administrativo de teste, foram selecionados e gerados documentos normativos típicos de gestão e contratações públicas do Estado de Mato Grosso, anonimizados conforme a LGPD:

| Documento | Tipo / Assunto | Páginas | Trechos Gerados | Caracteres Extraídos | Exigência de OCR | Status da Extração |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| `edital_pregao_014_2026.pdf` | Edital de Pregão Eletrônico (TIC / Notebooks) | 3 | 7 | 2.849 | Não | **Sucesso** (PDF nativo vetorial) |
| `portaria_normativa_023_2026.pdf` | Portaria de Gestão Documental e Prazos SPEI | 2 | 4 | 1.543 | Não | **Sucesso** (PDF nativo vetorial) |
| `manual_fiscalizacao_005_2026.pdf` | Manual Operacional de Fiscalização Contratual | 2 | 3 | 1.328 | Não | **Sucesso** (PDF nativo vetorial) |
| `oficio_digitalizado_legado_scanned.pdf` | Ofício de Comunicação Externa (Legado em papel) | 1 | 0 | 0 | **SIM (Exige OCR)** | **Interceptado com Alerta** |

**Total de Documentos no Acervo Ativo**: 3 documentos válidos (7 páginas, 14 trechos indexados no ChromaDB).  
**Documento Descartado para Trilha de OCR**: 1 documento digitalizado.

---

## 2. Detalhamento da Divisão em Trechos sem Cruzar Fronteiras de Página

Conforme preconizado na Seção 3.3 da Aula 13, a divisão em trechos (`chunking`) adota tamanho máximo de 600 caracteres com sobreposição de 100 caracteres, respeitando estritamente a fronteira de cada página:

- **Rastreabilidade Unitária**: Nenhum trecho cruza de uma página para outra, garantindo que o metadado `"pagina"` seja atômico e inequívoco.
- **Identificadores Estruturados**: Cada trecho recebe um identificador no formato `p{pagina}_t{indice}` (ex: `p1_t0`, `p2_t3`), facilitando auditoria e inspeção no índice vetorial.
- **Detecção Segura de OCR**: A função `extrair_paginas()` valida a presença de texto antes de enviar para indexação. Diante do arquivo `oficio_digitalizado_legado_scanned.pdf`, o sistema abortou a inserção lançando:
  > `ValueError: Nenhum texto extraído: o arquivo provavelmente é digitalizado e exige OCR — ver Aula 06.`
