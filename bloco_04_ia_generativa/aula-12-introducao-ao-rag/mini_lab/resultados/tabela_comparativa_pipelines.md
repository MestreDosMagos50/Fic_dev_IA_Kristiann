# Tabela Comparativa: Pipeline Ingênuo vs. Pipeline Protegido

Medição comparativa executada sobre as 14 perguntas do acervo do Mini LAB da Aula 12, conforme as categorias verificáveis por máquina da Seção 4.5 da apostila.

| Veredito | Pipeline Ingênuo | Pipeline Protegido |
| :--- | :---: | :---: |
| Acerto | 10 | 10 |
| Erro | 0 | 0 |
| Recusa indevida | 0 | 0 |
| Recusa no formato contratado | 0 | 4 |
| Resposta livre, exigindo leitura humana | 4 | 0 |
| Respostas com número sem lastro | 2 | 0 |

## Síntese dos Resultados Medidos

- **Perguntas Respondíveis (10 itens)**: O pipeline protegido manteve **10 acertos**, preservando a exatidão factual.
- **Perguntas Sem Resposta (4 itens)**: No pipeline ingênuo, obtiveram-se `4` respostas em texto livre (prosa variável não auditável por máquina) e `2` respostas contendo números inventados/calculados. No pipeline protegido, todas as **4 perguntas sem resposta** foram recusadas exatamente na fórmula padronizada `NÃO ENCONTRADO`.
- **Eliminação de Números Sem Lastro**: A Guarda 3 reduziu os números órfãos/alucinados de **2 para 0**.
- **Segurança Jurídica**: O assistente protegido nunca inventa uma cifra em processo administrativo: caso não encontre ancoragem literal, recusa de maneira inequívoca.