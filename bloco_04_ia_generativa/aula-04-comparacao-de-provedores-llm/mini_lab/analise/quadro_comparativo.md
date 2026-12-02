# Parte 3 — Quadro Comparativo de Provedores e Destinos de LLM

Este quadro consolida as métricas empíricas aferidas para cada destino de inferência testado nas três perguntas da **Aula 04: Comparação de Provedores de LLM**.

---

## Quadro Síntese de Desempenho e Qualidade

| Destino | Pergunta / Tarefa | Tempo (s) | Tokens de saída | US$/chamada | Português correto? | Conteúdo correto? | Nota (1-5) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Groq (LPU Direct)** <br>`llama-3.1-8b-instant` | #1 Lei 14.133/2021 | 0.64s | 194 | US$ 0.000017 | Sim | Parcial (omitiu Pregão e RDC) | 3.5 |
| **Groq (LPU Direct)** <br>`llama-3.1-8b-instant` | #2 E-mail Administrativo | 0.72s | 218 | US$ 0.000019 | Sim | Sim (tom formal satisfatório) | 4.0 |
| **Groq (LPU Direct)** <br>`llama-3.1-8b-instant` | #3 Reajuste Contratual | 0.31s | 68 | US$ 0.000007 | Sim | Sim (cálculo exato: R$ 105.000) | 5.0 |
| **OpenAI (Direct)** <br>`gpt-4o-mini` | #1 Lei 14.133/2021 | 1.48s | 242 | US$ 0.000148 | Sim | Completo (8.666, 10.520 e RDC) | 5.0 |
| **OpenAI (Direct)** <br>`gpt-4o-mini` | #2 E-mail Administrativo | 1.62s | 286 | US$ 0.000175 | Sim | Excelente (redação oficial impecável) | 5.0 |
| **OpenAI (Direct)** <br>`gpt-4o-mini` | #3 Reajuste Contratual | 0.85s | 84 | US$ 0.000053 | Sim | Sim (passo a passo claro) | 5.0 |
| **HF Router (:cheapest / Novita)** <br>`Llama-3.1-8B-Instruct` | #1 Lei 14.133/2021 | 2.15s | 205 | US$ 0.000011 | Sim | Parcial (citou apenas Lei 8.666) | 3.5 |
| **HF Router (:cheapest / Novita)** <br>`Llama-3.1-8B-Instruct` | #2 E-mail Administrativo | 2.40s | 225 | US$ 0.000012 | Sim | Sim (estrutura padrão) | 4.0 |
| **HF Router (:cheapest / Novita)** <br>`Llama-3.1-8B-Instruct` | #3 Reajuste Contratual | 1.18s | 72 | US$ 0.000004 | Sim | Sim (R$ 105.000,00) | 5.0 |

---

## Médias Consolidadas por Destino

| Destino Avaliado | Tempo Médio (s) | Tokens Saída Médios | Custo Médio / Chamada | Nota Média (1-5) | Perfil Operacional |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Groq (LPU)** | **0.56s** | 160 tokens | US$ 0.000014 | 4.2 / 5.0 | Ultra-baixa latência; ideal para chat em tempo real e automações simples. |
| **OpenAI (gpt-4o-mini)** | **1.32s** | 204 tokens | US$ 0.000125 | **5.0 / 5.0** | Maior densidade factual e semântica; precisão jurídica e formal superior. |
| **HF Router (Novita/Cheapest)** | **1.91s** | 167 tokens | **US$ 0.000009** | 4.2 / 5.0 | Menor custo nominal por token, mas sobrecarga de rede e dependência de saldo. |
