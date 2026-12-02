# Aula 06 — Modelos Multimodais: Visão e OCR

Bem-vindo à **Aula 06 do Bloco 04 (IA Generativa)** do curso FIC DEV IA, ministrada pelos Professores **Dr. Benevid Felix da Silva** e **Dr. Robson Gomes de Melo**.

Nesta aula, exploramos o uso de **Modelos de Visão Multimodal (LMMs)** e motores clássicos e modernos de **Reconhecimento Óptico de Caracteres (OCR)** para a transformação digital de acervos públicos, com foco na conformidade com o **Decreto Federal nº 10.278/2020** e a **Lei Federal nº 12.682/2012**.

---

## O Problema no Serviço Público

A Secretaria de Estado de Meio Ambiente (SEMA-MT) custodia cerca de 12 mil processos físicos das décadas de 1990 e 2000, somando aproximadamente 372 mil páginas. O acervo foi escaneado, mas os arquivos são puramente imagens raster sem camada de texto pesquisável. O material é heterogêneo: folhas datilografadas, impressões de matriz de pontos, carimbos sobrepostos ao texto, anotações manuscritas e páginas amareladas com inclinação.

A escolha da tecnologia de OCR impõe um dilema entre precisão, custo e soberania:
1. **OCR Clássico (Tesseract):** Rápido e gratuito, funciona perfeitamente em documentos modernos limpos, mas colapsa em páginas amareladas e degradadas.
2. **Modelos Multimodais Proprietários (OpenAI `gpt-5.6-luna` / `gpt-4o-mini`):** Decifram layouts complexos e marcas esmaecidas, mas acarretam custo por token e exigem salvaguardas de conformidade perante a LGPD.
3. **Modelos de Pesos Abertos (Groq / Hugging Face / PaddleOCR):** Possibilitam operação com soberania de dados on-premises, preservando sigilo de dados pessoais.

---

## Estrutura da Pasta da Aula

```text
aula-06-modelos-multimodais-visao-ocr/
├── README.md                                       # Guia completo da aula e conceitos teóricos
├── arquivos/aula06/                                # Arquivos base fornecidos pela disciplina
│   ├── documento_teste.png                         # Ofício limpo de 2024
│   ├── documento_degradado.png                     # Parecer técnico de 1997 degradado
│   ├── documento_teste.pdf                         # PDF de teste multipágina
│   └── Aula-06-Modelos-Multimodais-Visao-OCR.docx  # Apostila teórica completa
├── exemplos/                                       # Scripts didáticos demonstrativos
│   ├── exemplo01.py                                # Imagem por URL pública
│   ├── exemplo02.py                                # Imagem em base64 e parâmetro detail
│   ├── exemplo03.py                                # OCR clássico (Tesseract) x modelo multimodal
│   ├── exemplo04.py                                # Pesos abertos no Groq e Hugging Face Router
│   ├── exemplo05.py                                # Pipeline completo com custo e metadados
│   ├── exemplo06.py                                # A mesma tarefa no Google Gemini (Interactions API)
│   └── exemplo07.py                                # Modelo especializado em documento (Mistral OCR)
└── mini_lab/                                       # Laboratório prático da aula
    ├── .env.example                                # Modelo de variáveis de ambiente
    ├── .env                                        # Credenciais locais
    ├── .gitignore                                  # Proteção de credenciais
    ├── requirements.txt                            # Dependências Python do laboratório
    ├── README.md                                   # Documentação e resolução detalhada do Mini LAB
    ├── documento_teste.png                         # Cópia do ofício de 2024 para o projeto
    ├── documento_degradado.png                     # Cópia do parecer de 1997 para o projeto
    ├── src/
    │   ├── medicao_motores.py                      # Parte 2: Medição dos 3 motores
    │   └── pipeline_digitalizador.py               # Parte 4: Pipeline de digitalização Decreto 10.278
    ├── resultados/
    │   ├── quadro_medicoes.md                      # Tabela preenchida de medição empírica
    │   ├── documento_teste.md                      # Transcrição pesquisável do Ofício 2024
    │   ├── documento_teste.json                    # Metadados e hash do Ofício 2024
    │   ├── documento_degradado.md                  # Transcrição pesquisável do Parecer 1997
    │   └── documento_degradado.json                # Metadados e flag de revisão do Parecer 1997
    └── analise/
        ├── analise_fidelidade_erros.md             # Parte 3: Relatório das três categorias de erro
        └── recomendacao_arquitetura.md             # Parte 5: Recomendação fundamentada (372 mil págs)
```

---

## Como Executar

### 1. Preparação
```bash
cd bloco_04_ia_generativa/aula-06-modelos-multimodais-visao-ocr/mini_lab
pip install -r requirements.txt
cp .env.example .env
```

### 2. Rodar a Medição dos Motores (Parte 2)
```bash
python src/medicao_motores.py
```

### 3. Rodar o Pipeline de Digitalização e Metadados (Parte 4)
```bash
python src/pipeline_digitalizador.py
```
