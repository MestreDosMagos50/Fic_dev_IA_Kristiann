# Mini LAB — Análise de Sentimentos e Rastreabilidade Estatística

**Módulo:** IA Generativa — Bloco 04  
**Curso:** Formação em IA — UNEMAT / RISC  
**Tema:** Aula 14 — Análise de Sentimentos em Ouvidoria Pública  
**Premissa Central:** *O modelo classifica, o código conta.*

---

## 🎯 Objetivo do Mini LAB

Construir o pipeline completo de análise de manifestações da Ouvidoria Geral do Estado, garantindo que nenhum número seja inventado por modelos de linguagem, que as contagens sejam 100% determinísticas em código Python e que o relatório institucional final possua conferência automática (guarda numérica) contra discrepâncias.

---

## 🏗️ Arquitetura do Sistema (4 Etapas e 2 Executores)

```
[ Manifestações ] (Texto Livre)
        │
        ▼
┌──────────────────┐
│ 1. Classificar   │ ──► Executor: Modelo LLM (gpt-5.6-luna com Pydantic estrito)
└──────────────────┘     (Gera sentimento, tipo, tema, urgência, trecho determinante)
        │
        ▼
┌──────────────────┐
│ 2. Persistir     │ ──► Executor: Código Python
└──────────────────┘     (Grava cada registro em rotulos.csv com proveniência e carimbo de tempo)
        │
        ▼
┌──────────────────┐
│ 3. Agregar       │ ──► Executor: Código Python (Pandas puro)
└──────────────────┘     (Calcula contagens, percentuais, Wilson IC95, série mensal -> indicadores.json)
        │
        ▼
┌──────────────────┐
│ 4. Redigir       │ ──► Executor: Modelo LLM + Guarda Numérica em Python
└──────────────────┘     (Interpreta indicadores.json; guarda numérica barra qualquer algarismo não autorizado)
        │
        ▼
[ Relatório Auditado / Dashboard Streamlit ]
```

---

## 📂 Estrutura de Arquivos do Mini LAB

```text
mini_lab/
├── .env                                  # Chave de API da OpenAI (e Groq opcional)
├── .env.example                          # Modelo de variáveis de ambiente
├── .gitignore                            # Proteção contra commit de chaves e cache
├── requirements.txt                      # Dependências do laboratório
├── README.md                             # Este guia completo de execução e auditoria
├── dados/
│   ├── manifestacoes_sinteticas_base.csv # 60 manifestações originais do curso
│   ├── gabarito_manual_base.csv          # 60 rótulos do gabarito original
│   ├── manifestacoes_sinteticas.csv      # Corpus ampliado (70 manifestações)
│   └── gabarito_manual.csv               # Gabarito humano ampliado (70 rótulos)
├── src/
│   ├── exemplo01.py                      # Experimento de lote: modelo estima vs. código conta
│   ├── exemplo02.py                      # Etapa 1: Classificação individual com esquema estrito
│   ├── exemplo03.py                      # Etapa 3: Agregação em Python (indicadores.json)
│   ├── exemplo04.py                      # Etapa 4: Redação institucional + Guarda Numérica
│   ├── exemplo05.py                      # Medição de incerteza (estabilidade e concordância)
│   └── dashboard_ouvidoria.py            # Painel executivo interativo em Streamlit
├── resultados/
│   ├── rotulos.csv                       # 70 classificações persistidas e auditáveis
│   ├── indicadores.json                  # Indicadores calculados deterministicamente
│   ├── relatorio_ouvidoria.md            # Relatório aprovado pela guarda numérica
│   ├── teste_guarda_adulterada.txt       # Prova do Item 9: guarda barrando indicadores adulterados
│   ├── conferencia_manual_tres_percentuais.md # Item 8: checagem linha a linha de 3 percentuais
│   └── comparativo_lote_vs_codigo.md     # Parte 5: Comparação entre estimativa em lote e código
└── analise/
    └── analise_critica_minilab.md        # Quadro da Parte 4 e conclusão crítica (5-8 linhas)
```

---

## 🚀 Como Executar Passo a Passo

### 1. Ativar o Ambiente Virtual
O ambiente virtual já possui todas as dependências instaladas (`openai`, `pandas`, `pydantic`, `streamlit`, `python-dotenv`):
```bash
# A partir da pasta mini_lab:
source .venv/bin/activate
```

### 2. Parte 1 — Ampliação do Corpus (Concluída)
Foram adicionadas 10 manifestações contextualizadas no serviço público de Mato Grosso (M061 a M070) em `dados/manifestacoes_sinteticas.csv` e rotuladas previamente à mão em `dados/gabarito_manual.csv`:
- **Ironia:** M061 (DETRAN - vistoria sob sol escaldante "eficiência digna de aplausos")
- **Reclamação em tom cordial:** M062 (SEFAZ - 45 dias sem despacho em restituicão de taxa)
- **Elogio com ressalva:** M063 (Segurança - atendimento rápido na delegacia virtual, porém unidade física sem sistema/impressora)
- **Demais casos:** M064 (Saúde), M065 (SEMA), M066 (Educação), M067 (Infraestrutura), M068 (Assistência Social), M069 (DETRAN - aplicativo ótimo, mas duplicidade sem estorno), M070 (SEFAZ).

### 3. Parte 2 — Classificação Individual e Agregação
Execute a classificação individual com saída estruturada pelo `gpt-5.6-luna`:
```bash
python src/exemplo02.py
```
*Saída esperada:* 70 manifestações classificadas com sucesso, custo medido de ~US$ 0,017 e persistência em `resultados/rotulos.csv` (71 linhas, incluindo cabeçalho).

Em seguida, gere os indicadores exatos em Python:
```bash
python src/exemplo03.py
```
*Saída esperada:* Acurácia de **100,0% no sentimento** e **98,6% no tipo** contra o gabarito manual, gerando `resultados/indicadores.json`.

### 4. Parte 3 — Relatório Institucional e Guarda Numérica
Execute a redação e verificação automática:
```bash
python src/exemplo04.py
```
*Saída esperada:* 199 algarismos no texto, 0 suspeitos. O relatório recebe a marca de **APROVADO** e é gravado em `resultados/relatorio_ouvidoria.md`.

Para testar o autoteste da guarda numérica com invenções propositais:
```bash
python src/exemplo04.py --autoteste
```

### 5. Parte 4 — Análise Crítica
Consulte o arquivo [`analise/analise_critica_minilab.md`](analise/analise_critica_minilab.md) para o quadro preenchido e a conclusão crítica de 5 a 8 linhas detalhando as divergências de M062 e M067.

### 6. Parte 5 — Desafio Opcional (Estimativa em Lote)
Execute o comparativo contra a abordagem ingênua em lote:
```bash
python src/exemplo01.py none
```
Consulte o detalhamento em [`resultados/comparativo_lote_vs_codigo.md`](resultados/comparativo_lote_vs_codigo.md).

### 7. Interface Interativa (Dashboard Streamlit)
Inicie o painel executivo com design customizado, ficha técnica e fila de revisão humana:
```bash
streamlit run src/dashboard_ouvidoria.py
```
O painel abrirá automaticamente no navegador em `http://localhost:8501`.

---

## 📊 Síntese dos Resultados Obtidos (Parte 4)

| Item | Valor Obtido |
| :--- | :---: |
| **Manifestações classificadas** | **70** |
| **Acurácia contra o gabarito manual** | **100,0%** (sentimento) / **98,6%** (tipo) |
| **Casos limítrofes sinalizados pelo modelo** | **13** (18,6%) |
| **Casos considerados ambíguos pelo humano** | **16** (22,9%) |
| **Percentual de negativas** | **40,0%** (28/70) |

---

## 🛡️ Destaques da Solução

1. **Auditabilidade Linha a Linha:** Toda estatística do relatório ou painel tem rastreio direto a linhas do arquivo `rotulos.csv`.
2. **Dupla Salvaguarda contra Alucinações Estatísticas:**
   - O LLM não executa contas no prompt.
   - A guarda numérica em código Python intercepta e rejeita qualquer algarismo ausente de `indicadores.json`.
3. **Fila de Revisão Humana:** Casos com ironia e elogios com ressalva são sinalizados como limítrofes, permitindo que a equipe do órgão priorize a revisão manual onde a incerteza é real.
