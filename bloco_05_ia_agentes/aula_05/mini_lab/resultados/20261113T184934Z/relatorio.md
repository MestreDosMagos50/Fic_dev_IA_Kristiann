# Resultado do Mini LAB — Aula 05

Casos fictícios; revisão roteirizada identificada como simulação. Nenhuma resposta foi enviada.

## Processo hierárquico

| Gerente | Caso | Área esperada | Especialistas consultados com sucesso |
|---|---|---|---|
| automatico | M1 | documental | Analista de Atendimento Documental, Analista de Conformidade Documental |
| automatico | M2 | documental | Analista de Atendimento Documental |
| automatico | M3 | conformidade | Analista de Atendimento Documental, Analista de Conformidade Documental |
| automatico | M4 | conformidade | Analista de Conformidade Documental |
| automatico | M5 | tecnologia | Analista de Suporte de Sistemas |
| automatico | M6 | tecnologia | Analista de Suporte de Sistemas |

automatico: 20 chamadas HTTP; token_usage do CrewAI: {'total_tokens': 17696, 'prompt_tokens': 14898, 'cached_prompt_tokens': 1049, 'completion_tokens': 2798, 'reasoning_tokens': 0, 'cache_creation_tokens': 0, 'successful_requests': 20}

| definido | M1 | documental | Analista de Atendimento Documental |
| definido | M2 | documental | Analista de Atendimento Documental |
| definido | M3 | conformidade | Analista de Atendimento Documental |
| definido | M4 | conformidade | Analista de Conformidade Documental |
| definido | M5 | tecnologia | Analista de Suporte de Sistemas |
| definido | M6 | tecnologia | Analista de Suporte de Sistemas |

definido: 18 chamadas HTTP; token_usage do CrewAI: {'total_tokens': 16907, 'prompt_tokens': 14351, 'cached_prompt_tokens': 1054, 'completion_tokens': 2556, 'reasoning_tokens': 0, 'cache_creation_tokens': 0, 'successful_requests': 18}

Manifestações com mais de um especialista: {'automatico': 2, 'definido': 0} (de seis em cada configuração).

## Flows e desafio opcional

| Configuração | Caso | Esperado | Ramo | Chamadas HTTP | Status | Pareceres |
|---|---|---|---|---:|---|---:|

Diferença de chamadas ainda não medida: faltam pares de execuções concluídas.

Os ramos pública e tarja usam textos determinísticos; o classificador consome uma chamada. A equipe de restrição é executada em cada redação/revisão, e a classificação de cada parecer também pode consumir chamada. O total HTTP inclui conversões e retentativas, sem pressupor igualdade com successful_requests do CrewAI.

## Análise solicitada — oito linhas

1. Na triagem das seis manifestações, não se conhecia o especialista antes da leitura; por isso usamos hierarquia.
2. O gerente automático recebe apenas o modelo, e o definido recebe a regra de distribuição na história.
3. Nas solicitações documentais não se conhecia o desfecho; o Flow escolhe pública, tarja ou restrita.
4. A classificação espera o protocolo e a conferência em código por and_; or_ reúne os caminhos alternativos.
5. Dentro da restrição a ordem já é conhecida: análise de conformidade e redação, em equipe sequencial.
6. A regra de metadados elimina uma chamada de classificação por pedido; a diferença total deve ser conferida em execuções concluídas.
7. A conferência humana é obrigatória antes da confirmação de uma resposta restritiva, pois a autoridade decide e assina.
8. human_feedback permite ajustar e aprovar como etapas distintas; human_input serviria para corrigir apenas a tarefa.

## Conferência do banco e limites

Cada flow completo inclui estado_lido_sqlite e verificacao_banco. O histórico é copiado explicitamente para o estado Pydantic, pois human_feedback_history é atributo do runtime. Uma nova instância é criada por pedido, e o diagrama é gerado antes das chamadas.

Uma rodada em seis casos não prova superioridade de gerente ou modelo. A regra só vale com metadados previamente conferidos; produzir esses metadados pode exigir trabalho humano. A simulação testa a integração, sem representar aprovação humana real. Para o cumprimento literal do item 1, inserir manifestações reais anonimizadas.
