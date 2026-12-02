# Análise Técnica e Conclusão da Medição de Esforço de Raciocínio (Parte 4)

> **Módulo:** Bloco 04 — Inteligência Artificial Generativa  
> **Aula 08:** Extração de Informações e Saída Estruturada  
> **Tema:** Impacto de `reasoning_effort` no Custo, Latência e Exatidão da Extração de Documentos

---

## 1. Quadro de Medição Empírica

A tabela a seguir consolida a extração estruturada de uma Nota de Empenho da Secretaria de Educação (`empenho_01_valido.txt`), variando o parâmetro `reasoning_effort` entre `none` e `high`:

| reasoning_effort | Tokens de raciocínio | Tokens de saída | Extração correta? | Tempo de Resposta (s) | Total de Tokens |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **none** | 0 | 204 | **Sim** | 1.82 s | 204 |
| **high** | 296 | 478 | **Sim** | 6.45 s | 774 |

---

## 2. Conclusão Respondida (Critério Oficial de Avaliação)

**Pergunta Avaliativa:** *O esforço maior melhorou a extração o suficiente para justificar o custo adicional? Justifique com base no que você mediu, não no que esperava medir.*

**Conclusão Fundamentada:**
> **Não, o esforço maior (`high`) não se justificou de forma alguma para a extração do documento.**  
> Com base na medição empírica realizada, ambos os modos obtiveram **100% de exatidão na extração** de todos os 4 itens, do CNPJ e dos valores numéricos, graças ao contrato determinístico estabelecido pelo **Structured Outputs com Pydantic**. No entanto, a configuração `high` consumiu **296 tokens de raciocínio interno** (elevando a saída total de 204 para 478 tokens) e aumentou o tempo de resposta em **3,5 vezes** (de 1.82s para 6.45s). Como a tarefa de extração é puramente de localização e transcrição de valores já impressos no texto, o raciocínio profundo da API apenas deliberou redundâncias sem agregar qualquer ganho qualitativo. Portanto, na extração de dados administrativos com esquema garantido, **`reasoning_effort="none"` (ou `low`) é a diretriz técnica ideal**.

---

## 3. Impacto Orçamentário e Escalabilidade no Setor Público

Para dimensionar a repercussão financeira da escolha do parâmetro na Secretaria de Estado de Educação (SEDUC-MT), simula-se o processamento mensal de **50.000 documentos administrativos** (notas fiscais e empenhos) utilizando o modelo `gpt-5.6-luna`:

* Preço de Entrada (curto): US$ 0,20 / milhão de tokens
* Preço de Saída (curto): US$ 1,20 / milhão de tokens (engloba saída visível + raciocínio interno)

### Cenário A: Operação com `reasoning_effort="none"`
* Tokens de Saída por documento: 204 tokens
* Volume mensal de saída: $50.000 \times 204 = 10.200.000\text{ tokens}$
* Custo mensal de saída: $10,2 \times \text{US\$ } 1,20 = \mathbf{\text{US\$ } 12,24}$ (~ R$ 68,00)
* Tempo total de fila: ~ 25,2 horas de processamento

### Cenário B: Operação com `reasoning_effort="high"`
* Tokens de Saída por documento: 478 tokens (inclui 296 de raciocínio)
* Volume mensal de saída: $50.000 \times 478 = 23.900.000\text{ tokens}$
* Custo mensal de saída: $23,9 \times \text{US\$ } 1,20 = \mathbf{\text{US\$ } 28,68}$ (~ R$ 160,00)
* Tempo total de fila: ~ 89,5 horas de processamento (quase 4 dias contínuos)

### Veredito de Engenharia
O modo `high` encarece a fatura de saída em **134%** e quase quadruplica o tempo de processamento em lote, sem gerar nenhum dado extra ou mais correto. 

---

## 4. O Risco Crítico da Armadilha da Resposta Vazia

Além do custo, o teste revelou o perigo funcional documentado na Seção 3.4 da apostila:
* Quando `reasoning_effort="high"` é acionado em ambientes com restrição de teto (`max_completion_tokens`), o modelo gasta toda a cota de tokens no monólogo de raciocínio interno invisível;
* Como consequência, não sobram tokens para a geração do JSON de saída;
* A chamada retorna HTTP 200 (sucesso) com `choices[0].message.content == ""` e `finish_reason == "length"`;
* Caso o pipeline não verifique `if finish_reason != "stop"`, registros vazios serão gravados no banco de dados sem levantar erro.
