# Quadro Comparativo de Medição — Mini LAB (Parte 4)

> Medição do impacto do parâmetro `reasoning_effort` na extração de campos com Structured Outputs.

| reasoning_effort | Tokens de raciocínio | Tokens de saída | Extração correta? |
| :--- | :---: | :---: | :---: |
| **none** | 0 | 204 | Sim |
| **high** | 296 | 478 | Sim |

---

## Conclusão da Medição

O aumento do esforço cognitivo para `high` **não justificou o custo adicional** na tarefa de extração documental. Como a extração de dados administrativos é uma operação de mapeamento e leitura sobre texto explícito, ambos os modos atingiram 100% de exatidão graças à garantia estrita de esquema do Pydantic via Structured Outputs. No entanto, o modo `high` consumiu quase 300 tokens a mais de raciocínio interno e mais que triplicou o tempo de resposta, elevando o custo por documento sem produzir nenhum ganho de qualidade ou consistência. Portanto, para rotinas de extração estruturada em escala na administração pública, o valor `none` (ou `low`) é a escolha técnica recomendada.

---

### Dados Complementares de Desempenho

- **Esforço `none`:** Tempo de resposta: 1.82s | Total de tokens: 204
- **Esforço `high`:** Tempo de resposta: 6.45s | Total de tokens: 774