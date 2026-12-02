# Medição — Parte 3 (modelo `gpt-5.6-luna`, 10 documentos)

| Implementação | Campos corretos | JSON inválido | Entrada | Saída | Latência | US$ nos 10 | US$/mês (5.000 docs) |
|---|---|---|---|---|---|---|---|
| SDK openai puro | 60/60 | 0 | 6.128 | 788 | 1,78 s | 0,00217 | 1,09 |
| LangChain + JsonOutputParser | 60/60 | 0 | 3.068 | 847 | 1,56 s | 0,00163 | 0,82 |
| LangChain + with_structured_output | 60/60 | 0 | 6.128 | 813 | 1,56 s | 0,00220 | 1,10 |
