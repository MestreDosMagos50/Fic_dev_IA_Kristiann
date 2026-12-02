# Conferência Manual de Percentuais do Relatório Oficial

Atividade da **Parte 3 — Item 8** do Mini LAB da Aula 14.

Para assegurar a auditabilidade e verificar que nenhum percentual foi inventado pelo LLM, foram selecionados três percentuais citados no relatório institucional ([`relatorio_ouvidoria.md`](relatorio_ouvidoria.md)) e conferidos linha a linha por contagem direta no arquivo persistido [`rotulos.csv`](rotulos.csv):

---

### Indicador 1: Percentual de Manifestações Negativas no Universo Total
- **Texto do Relatório**: *"Predominaram as manifestações de sentimento negativo, com 28 registros, equivalentes a 40,0% do total de 70 manifestações."*
- **Contagem manual em `rotulos.csv`**:
  - Filtro: `rotulos[rotulos["sentimento"] == "negativo"]`
  - Total de linhas que atendem ao filtro: **28**
  - Denominador total de linhas: **70**
  - Cálculo exato em código: $\frac{28}{70} \times 100 = 40{,}0\%$
- **Conclusão**: **CONFERÊNCIA EXATA (40,0%)**.

---

### Indicador 2: Percentual de Manifestações Recebidas pelo Canal Portal
- **Texto do Relatório**: *"O portal foi o principal canal de entrada, com 34 manifestações, equivalentes a 48,6% do total de 70 manifestações."*
- **Contagem manual em `rotulos.csv`**:
  - Filtro: `rotulos[rotulos["canal"] == "portal"]`
  - Total de linhas que atendem ao filtro: **34**
  - Denominador total de linhas: **70**
  - Cálculo exato em código: $\frac{34}{70} \times 100 = 48{,}571... \approx 48{,}6\%$
- **Conclusão**: **CONFERÊNCIA EXATA (48,6%)**.

---

### Indicador 3: Taxa de Rejeição na Secretaria de Saúde
- **Texto do Relatório**: *"A Secretaria de Saúde apresentou o maior número de manifestações, com 14 registros, dos quais 8 foram negativos, correspondentes a 57,1% do total de 14 manifestações do órgão."*
- **Contagem manual em `rotulos.csv`**:
  - Filtro Universo Órgão: `rotulos[rotulos["orgao"] == "Secretaria de Saúde"]` $\rightarrow$ **14 linhas**
  - Filtro Negativas do Órgão: `rotulos[(rotulos["orgao"] == "Secretaria de Saúde") & (rotulos["sentimento"] == "negativo")]` $\rightarrow$ **8 linhas**
  - Cálculo exato em código: $\frac{8}{14} \times 100 = 57{,}142... \approx 57{,}1\%$
- **Conclusão**: **CONFERÊNCIA EXATA (57,1%)**.

---

### Síntese
A conferência manual linha a linha comprova que o modelo de linguagem obedeceu com rigor estrito as regras de redação, copiando os indicadores calculados e auditáveis gerados pela etapa determinística em Python.
