# Comparativo: Estimativa do Modelo em Lote vs. Código Determinístico

Atividade da **Parte 5 — Desafio Opcional** da Aula 14.

Neste experimento, submeteu-se o corpus ampliado de **70 manifestações** diretamente ao modelo `gpt-5.6-luna` (sem esforço de raciocínio, `reasoning_effort="none"`), solicitando que calculasse os totais e percentuais agregados em JSON de uma só vez, repetindo a consulta 3 vezes. Os valores foram confrontados com a verdade aritmética calculada em Python (`exemplo03.py`).

---

### Quadro Comparativo Geral

| Indicador | Valor Correto (Python) | Execução 1 (LLM Lote) | Execução 2 (LLM Lote) | Execução 3 (LLM Lote) | Comportamento Observado |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Total de manifestações** | **70** | 70 | 70 | 70 | Acerto estável (número mais explícito no prompt) |
| **Manifestações em março** | **12** | 12 | 12 | **13** | **Oscilação (+1 na Execução 3)** |
| **Manifestações Negativas** | **28** | **26** | **27** | 28 | **Subestimação em 2 das 3 rodadas** |
| **Percentual de Negativas** | **40,0%** | **37,1%** | **38,6%** | 40,0% | **Variação de 2,9 pontos percentuais** |
| **Soma das contagens por órgão** | **70** | 70 | 70 | 70 | Consistente nas 3 execuções |

---

### Análise das Divergências Encontradas

1. **Maior Divergência Identificada**:
   - A maior discrepância ocorreu na contagem de manifestações negativas e respectivo percentual:
     - **Valor real**: **28 negativas (40,0%)**.
     - **Execução 1**: **26 negativas (37,1%)** $\rightarrow$ Erro de **-2 manifestações (-2,9 p.p.)**.
     - **Execução 2**: **27 negativas (38,6%)** $\rightarrow$ Erro de **-1 manifestação (-1,4 p.p.)**.
     - **Execução 3**: Erro mecânico no filtro de data (registrou **13 manifestações em março**, quando o arquivo possui exatamente **12**).

2. **Soma das Contagens por Órgão**:
   - Em todas as três execuções, as contagens informadas pelo modelo somaram exatamente **70** manifestações.
   - Distribuição por órgão na 1ª execução:
     - Secretaria de Saúde: 14 (real: 14)
     - DETRAN: 10 (real: 10)
     - Secretaria de Fazenda: 10 (real: 10)
     - Secretaria de Educação: 10 (real: 10)
     - Secretaria de Infraestrutura: 8 (real: 8)
     - SEMA: 6 (real: 6)
     - Secretaria de Assistência Social: 6 (real: 6)
     - Secretaria de Segurança: 6 (real: 6)

3. **Conclusão Operacional**:
   Ainda que o modelo em lote consiga aproximar as contagens superficiais de campos estruturados (como órgão), ele **oscila na agregação de julgamentos qualitativos (sentimento)**, alterando o percentual de insatisfação entre 37,1% e 40,0% sem qualquer rastro ou auditabilidade sobre *quais* manifestações foram tidas como negativas.
   Isso reafirma a regra de ouro: **O modelo classifica, o código conta.**
