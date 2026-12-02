# Comparação de Estratégias de Chunking — Mini LAB Aula 12

Medição executada sobre acervo real de 3 editais (3 documentos) com 10 perguntas com gabarito objetivo.

| Estratégia | Chunks | recall@3 | Acerto | Contexto Médio | Custo Estimado |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `fixo_400` | 119 | 60.0% | 70.0% | 447 tokens | US$ 0.00110 |
| `paragrafos` | 303 | 80.0% | 60.0% | 313 tokens | US$ 0.00085 |
| `clausula_com_titulo` | 245 | 100.0% | 100.0% | 409 tokens | US$ 0.00109 |

## Decisão e Justificativa de Engenharia

**Estratégia Adotada**: `clausula_com_titulo`.

- **Por que não `fixo_400`?**: O corte cego a cada 400 caracteres quebra cláusulas ao meio e elimina o sinal de cabeçalho do documento, provocando quedas no recall e respostas contaminadas por trechos do edital vizinho.
- **Por que não `paragrafos` puro?**: A divisão simples por parágrafo preserva a integridade redacional, mas cláusulas curtas perdem a associação temática com o objeto e o número do edital, confundindo a recuperação quando múltiplos editais com estrutura idêntica coexistem no acervo.
- **Vantagem de `clausula_com_titulo`**: Ao injetar no topo do chunk o rótulo do pregão e o título da seção (ex: `[Edital de Pregão 015/2026 — serviços em nuvem | 11. DOS PRAZOS DE ENTREGA]`), tanto o embedding quanto a LLM discriminam perfeitamente a origem normativa do trecho, garantindo a maior taxa de acerto sem inflar o contexto excessivamente.