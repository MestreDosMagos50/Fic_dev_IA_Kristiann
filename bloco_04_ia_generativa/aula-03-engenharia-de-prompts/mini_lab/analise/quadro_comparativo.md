# Parte 4 — Quadro de Análise Comparativa dos Prompts

Este quadro consolida os resultados da comparação entre os três prompts testados para a tarefa de redação do ofício ao cidadão João Silva (Processo 2026/001234), conforme as diretrizes da **Aula 03: Engenharia de Prompts**.

---

## Tabela Comparativa

| Critério | Prompt A (Zero-shot) | Prompt B (Estruturado à mão) | Prompt C (Auxílio da IA - Metaprompt) |
| :--- | :--- | :--- | :--- |
| **Tamanho do prompt (caracteres)** | 62 caracteres | 738 caracteres | 1.154 caracteres |
| **O documento saiu pronto para assinar?** | Não | **Sim** | Não |
| **Quantas lacunas entre colchetes restaram?** | 17 lacunas | **0 lacunas** | 3 lacunas |
| **Inventou algum dado ausente do enunciado?** | Sim (criou canais de contato, prazos genéricos) | **Não** (ater-se estritamente ao contexto) | **Não** (respeitou restrição explícita de não invenção) |
| **Tom adequado a documento oficial (1 a 5)** | 3 | **5** | **5** |
| **Respeitou o formato pedido (1 a 5)** | 2 | **5** | 4 |
| **Tempo até um documento utilizável** | ~10 a 15 minutos (preenchimento manual extenso) | **Imediato (~30 segundos para leitura de conferência)** | ~2 a 3 minutos (preenchimento de dados de assinatura) |

---

## Análise Detalhada dos Resultados

### 1. Prompt A (Zero-Shot)
* **Vantagem:** Escrita quase instantânea (apenas 62 caracteres).
* **Problema:** Como o modelo não recebeu dados do processo, cidadão ou prazo, ele recorreu ao comportamento estatístico padrão: gerou um modelo de formulário com **17 lacunas entre colchetes**. No serviço público, esse resultado é inútil como documento pronto, repassando todo o esforço de coleta de dados e redação de volta para o servidor humano.

### 2. Prompt B (Estruturado à Mão)
* **Vantagem:** Apresentou o melhor equilíbrio entre especificidade e resultado prático.
* **Resultado:** O modelo respeitou todas as seções (Persona, Contexto, Tarefa, Formato e Critérios de Sucesso). Utilizou a identificação numérica `OF-ADMIN-0456/2026`, manteve exatamente três parágrafos, citou os 15 dias úteis sem inventar leis inexistentes e resultou em **zero lacunas entre colchetes**. O documento está **pronto para assinatura**.

### 3. Prompt C (Metaprompting com IA)
* **Vantagem:** O metaprompt adicionou uma restrição preventiva fundamental: impediu o modelo de converter os "15 dias úteis" em uma data do calendário civil (o que evitaria erros graves com feriados municipais/estaduais não informados).
* **Problema:** Por ser excessivamente genérico quanto ao formato administrativo, o prompt elaborado pela IA autorizou explicitamente o uso de campos entre colchetes para preenchimento posterior (`[Nome da Autoridade]`, `[Cargo]`, `[Número do Ofício]`). Com isso, a resposta final demandou intervenção humana adicional antes de ser expedida.
