# Análise Crítica e Conclusão — Mini LAB Aula 14

Documento de resposta às exigências da **Parte 4** da Aula 14 (*Análise de Sentimentos*).

---

### Quadro de Indicadores Consolidados

| Item | Valor Obtido | Descrição / Observação |
| :--- | :---: | :--- |
| **Manifestações classificadas** | **70** | Censo completo (60 do corpus original + 10 novas elaboradas) |
| **Acurácia contra o seu gabarito** | **100,0%** (sentimento) <br> **98,6%** (tipo) | 70/70 acertos no sentimento; 69/70 acertos na categoria de tipo |
| **Casos limítrofes sinalizados pelo modelo** | **13 (18,6%)** | 10 do corpus base + 3 novas (M061, M063, M069) |
| **Casos que você considerou ambíguos** | **16 (22,9%)** | 12 do corpus base + 4 novas (M061, M062, M063, M069) |
| **Percentual de negativas** | **40,0%** | Exatamente 28 manifestações negativas em 70 |

---

### Conclusão Crítica (5 a 8 linhas)

Nas dez novas manifestações, o modelo alcançou 100% de convergência na polaridade de sentimento, mas divergiu no tipo em **M067** (onde o texto *"a cabeceira da ponte cedeu parcialmente e há risco grave de desabamento..."* foi rotulado pelo modelo como `denuncia`, enquanto o gabarito registrava `reclamacao`) e na autodeclaração de ambiguidade em **M062** (onde a reclamação em tom cordial *"cumprimento-os cordialmente... já se passaram quarenta e cinco dias úteis..."* recebeu rótulo `negativo`, mas com ambiguidade marcada como `clara`, omitindo a disputa interpretativa). O que essas manifestações têm em comum é o uso de **linguagem técnica ou institucional formal sobrepondo categorias normativas estritas**: a M062 mascara a queixa por trás de fórmulas de polidez burocrática, impedindo o modelo de reconhecer a própria incerteza, enquanto a M067 relata risco severo de dano coletivo, operando na fronteira cinzenta entre a insatisfação com a infraestrutura e a denúncia de perigo iminente. Essa divergência demonstra que a autodeclaração de limítrofes auxilia a triagem humana, mas não a substitui, confirmando que a integridade analítica exige julgamento pelo modelo associado à validação do servidor.
