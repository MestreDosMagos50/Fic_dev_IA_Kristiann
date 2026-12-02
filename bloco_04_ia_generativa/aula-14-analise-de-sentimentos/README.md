# Aula 14 — Análise de Sentimentos

**Bloco 04:** IA Generativa | **Curso:** Formação em IA — UNEMAT / RISC  
**Autores:** Prof. Dr. Benevid Felix da Silva e Prof. Dr. Robson Gomes de Melo  

---

## 📌 Visão Geral & Problema

Ouvidorias públicas recebem milhares de manifestações anuais em linguagem natural livre. A tentação comum diante de modelos de linguagem (LLMs) é enviar o conjunto inteiro em um único prompt pedindo relatórios estatísticos diretos (*"informe o percentual de negativas por órgão"*). 

Essa abordagem falha criticamente porque **modelos de linguagem não contam; eles estimam**. Eles produzem textos institucionalmente elegantes com percentuais plausíveis, mas alucinados, instáveis entre execuções e desprovidos de lastro auditável. No setor público, decisões orçamentárias e relatórios sob a Lei nº 13.460/2017 exigem rastreabilidade que resista à fiscalização de órgãos de controle.

A solução conceitual e arquitetural desta aula consolida-se em uma regra definitiva:  
> **O modelo classifica, o código conta.**

---

## 🏛️ As Quatro Etapas da Arquitetura Correta

| Etapa | Executor | Entrada | Saída | Papel |
| :--- | :--- | :--- | :--- | :--- |
| **1. Classificar** | **Modelo LLM** | Uma manifestação isolada | Objeto estruturado (`Classificacao`) | Avalia polaridade, intensidade ordinal, tema fechado, urgência e ambiguidade. |
| **2. Persistir** | **Código Python** | Objetos validados | `rotulos.csv` | Grava cada decisão com metadados, identificador do modelo e timestamp UTC. |
| **3. Agregar** | **Código Python** | `rotulos.csv` | `indicadores.json` | Executa a aritmética exata (contagens, percentuais, Wilson IC95, série mensal e recortes). |
| **4. Redigir** | **Modelo LLM + Código** | `indicadores.json` | `relatorio_ouvidoria.md` | Redige a interpretação textual, submetida a uma **Guarda Numérica** em Python que barra qualquer número inventado. |

---

## 📂 Organização da Pasta

- [`exemplos/`](exemplos/): Scripts e bases sintéticas de referência distribuídos na aula.
- [`mini_lab/`](mini_lab/): Resolução completa e homologada do Mini LAB:
  - [`mini_lab/dados/`](mini_lab/dados/): Corpus ampliado para 70 manifestações e gabarito manual.
  - [`mini_lab/src/`](mini_lab/src/): Pipeline executável (`exemplo01.py` a `exemplo05.py`) e painel interativo `dashboard_ouvidoria.py`.
  - [`mini_lab/resultados/`](mini_lab/resultados/): Artefatos gerados (`rotulos.csv`, `indicadores.json`, `relatorio_ouvidoria.md`, conferências manuais e teste de adulteração).
  - [`mini_lab/analise/`](mini_lab/analise/): Análise crítica das divergências e conclusão exigida na Parte 4.

---

## 🚀 Como Iniciar

Acesse o diretório do laboratório para executar o ciclo completo ou rodar a interface:
```bash
cd mini_lab
source .venv/bin/activate
streamlit run src/dashboard_ouvidoria.py
```
Consulte as instruções completas no [README do Mini LAB](mini_lab/README.md).
