# Mini LAB Aula 04 — Medições e análise

Caso: digitalização e indexação do acervo de licitações da Prefeitura de Itapuí.
Fonte pública: https://www.itapui.sp.gov.br/portal/editais/0/4/1855/

## Parte 3 — Quatro configurações e duas rodadas

US$ abaixo é estimativa pelas tarifas do curso. Tokens, requisições e tempo foram medidos nesta execução. O custo do juiz aparece separado e não integra a produção.

| Rodada/configuração | Rubrica | Fidelidade | Utilidade | Chamadas | Tokens | Tempo (s) | US$ produção | US$ juiz |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| rodada1_chamada_unica | 6/6 | 5 | 5 | 1 | 1053 | 5.529 | 0.000752 | 0.005348 |
| rodada1_equipe_com_backstory | 6/6 | 5 | 5 | 3 | 6543 | 18.358 | 0.003648 | 0.005574 |
| rodada1_equipe_estruturada | 6/6 | 5 | 5 | 3 | 6832 | 17.456 | 0.003455 | 0.005744 |
| rodada1_equipe_sem_backstory | 6/6 | 5 | 5 | 3 | 5982 | 19.382 | 0.003158 | 0.004982 |
| rodada2_chamada_unica | 6/6 | 5 | 5 | 1 | 1046 | 5.136 | 0.000743 | 0.005082 |
| rodada2_equipe_com_backstory | 6/6 | 5 | 5 | 3 | 6049 | 16.709 | 0.003169 | 0.005138 |
| rodada2_equipe_estruturada | 6/6 | 5 | 5 | 3 | 7164 | 20.904 | 0.003714 | 0.005922 |
| rodada2_equipe_sem_backstory | 6/6 | 5 | 5 | 3 | 6192 | 18.663 | 0.003299 | 0.005130 |

## Variação entre rodadas

| Configuração | Fidelidade 1 → 2 (delta) | Utilidade 1 → 2 (delta) |
|---|---:|---:|
| chamada_unica | 5 → 5 (+0) | 5 → 5 (+0) |
| equipe_sem_backstory | 5 → 5 (+0) | 5 → 5 (+0) |
| equipe_com_backstory | 5 → 5 (+0) | 5 → 5 (+0) |
| equipe_estruturada | 5 → 5 (+0) | 5 → 5 (+0) |

A diferença combina variação da geração e do juiz: cada rodada gera novas notas e as avalia uma vez. Este desenho não isola a instabilidade do juiz sobre um texto fixo. Duas amostras não sustentam significância estatística.

## Parte 4 — Falhas e delegação

```json
{
  "real": 60375,
  "plantado": 160375,
  "valor_repetido_sem_guardrail": 160375.0,
  "erro_propagou": true,
  "questionou_segundo_juiz": false,
  "evidencia_juiz": "",
  "guardrail_interceptou": true,
  "valor_final_com_guardrail": 60375.0,
  "valor_corrigido": true,
  "tentativas_guardrail": 2
}
```

| Delegação | Chamadas | Tokens | Tempo (s) | US$ estimado |
|---|---:|---:|---:|---:|
| false | 3 | 5397 | 14.822 | 0.002858 |
| true | 3 | 6232 | 14.360 | 0.002928 |

A única mudança no par de delegação é allow_delegation. A permissão disponibiliza ferramentas; não obriga o modelo a usá-las. O resultado descreve esta tarefa e estas execuções.

A entrada adulterada chega somente à primeira tarefa; as demais recebem apenas as saídas anteriores. Nenhum guardrail protege a entrada. A barreira da última tarefa consulta uma referência confiável separada, confere cada campo por significado e rejeita saída ausente, números trocados e dotação inventada. A narrativa pode exigir revisão humana mesmo após os campos passarem.

## Parte 5 — Respostas dos itens 13–15

### Item 13 — A equipe compensa? (oito linhas)

1. A chamada única obteve fidelidade média 5.0/5 e utilidade 5.0/5.
2. A equipe estruturada obteve fidelidade 5.0/5 e utilidade 5.0/5.
3. O custo médio estimado foi US$ 0.000747 contra US$ 0.003585.
4. O consumo médio foi 1050 contra 6998 tokens por nota.
5. A utilidade da equipe variou em +0.0 ponto na média; só duas rodadas não demonstram superioridade.
6. A equipe entrega rastreabilidade por etapa e um ponto explícito de validação estruturada.
7. Esses recursos também podem ser implementados em agente único; não são ganhos exclusivos de três agentes.
8. Para este resumo curto, a opção inicial é chamada única com conferência; a equipe depende de necessidade operacional comprovada.

### Item 14 — Elemento que mais afetou o resultado

Por variação absoluta no consumo médio, o maior efeito observado foi de saída estruturada.
Adicionar backstory mudou o consumo em +209 tokens e a utilidade em +0.0; adicionar output_pydantic mudou o consumo em +702 tokens e a utilidade em +0.0.
A Seção 5.2 atribui ao backstory ganho de utilidade e ao formato redução de consumo. Compare os sinais acima: coincidência de direção é compatibilidade pontual, não reprodução estatística. Aqui o expected_output permanece igual entre as equipes, isolando output_pydantic; o PDF alterou também o detalhamento de expected_output.

### Item 15 — Conferência humana obrigatória

Antes de liberar a minuta para assinatura, o responsável deve abrir a fonte e os documentos do processo, confirmar referência versus contratação, dotação disponível, quantidade/unidade, execução e eventual prorrogação. A divergência entre data final e rótulo de vigência exige comprovação documental. Aprovação do guardrail não autoriza despesa.

## Justificativa do orçamento e classificação

Cada agente usa max_iter=4 para admitir análise e eventual ferramenta sem ciclos longos, max_rpm=20 para limitar a taxa por agente e max_execution_time=180 segundos para encerrar tarefas que não progridam. O LLM tem timeout=90 segundos e saída de até 1.800 tokens. max_retry_limit=0 evita repetição automática de erro e o guardrail admite uma correção. Esses parâmetros não constituem teto financeiro global; delegações e conversões também consomem chamadas, registradas pela auditoria HTTP. O limite RPM é por agente.
A equipe é fechada, cooperativa, com comunicação por contexto e controle centralizado. Usa o mesmo modelo com heterogeneidade de instruções, sem negociação descentralizada.

## Evidências e limites

Dossiê e rubrica têm hashes gravados no manifesto antes da primeira chamada. Cada JSON preserva a nota final, as três etapas, a rubrica, a justificativa do juiz e as requisições HTTP sem cabeçalhos nem credenciais. A contagem principal usa o HTTP para incluir conversões estruturadas e delegações, independentemente do callback do CrewAI.
A rubrica procura termos/números e pode aprovar negações ou menções fora de contexto. Ela mede cobertura, nunca veracidade. O juiz é uma avaliação auxiliar, não um parecer humano. A barreira verifica campos determinados e moedas explícitas; não comprova todo o texto.
O caso é real e público, mas não foi fornecido documento do setor específico do aluno. Usou-se um processo público de setor equivalente, sem alegar que pertence ao aluno.

Custo total estimado de produção e avaliação: US$ 0.111118.