# Resultado do Mini LAB — Aula 05

Casos fictícios; revisão roteirizada identificada como simulação. Nenhuma resposta foi enviada.

As duas configurações hierárquicas ainda não têm execução concluída. Consulte falha.json quando presente.

## Processo hierárquico

| Gerente | Caso | Área esperada | Especialistas consultados com sucesso |
|---|---|---|---|
## Flows e desafio opcional

| Configuração | Caso | Esperado | Ramo | Chamadas HTTP | Status | Pareceres |
|---|---|---|---|---:|---|---:|

Diferença observada de chamadas (modelo menos regra): {}.

Os ramos pública e tarja usam textos determinísticos; o classificador consome uma chamada. A equipe de restrição é executada em cada redação/revisão, e a classificação de cada parecer também pode consumir chamada. O total HTTP inclui conversões e retentativas, sem pressupor igualdade com successful_requests do CrewAI.

## Análise solicitada — oito linhas

1. Na triagem das seis manifestações, não se conhecia o especialista antes da leitura; por isso usamos hierarquia.
2. O gerente automático recebe apenas o modelo, e o definido recebe a regra de distribuição na história.
3. Nas solicitações documentais não se conhecia o desfecho; o Flow escolhe pública, tarja ou restrita.
4. A classificação espera o protocolo e a conferência em código por and_; or_ reúne os caminhos alternativos.
5. Dentro da restrição a ordem já é conhecida: análise de conformidade e redação, em equipe sequencial.
6. A regra de metadados elimina uma chamada de classificação por pedido; diferenças totais medidas estão na tabela.
7. A conferência humana é obrigatória antes da confirmação de uma resposta restritiva, pois a autoridade decide e assina.
8. human_feedback permite ajustar e aprovar como etapas distintas; human_input serviria para corrigir apenas a tarefa.

## Conferência do banco e limites

Cada flow completo inclui estado_lido_sqlite e verificacao_banco. O histórico é copiado explicitamente para o estado Pydantic, pois human_feedback_history é atributo do runtime. Uma nova instância é criada por pedido, e o diagrama é gerado antes das chamadas.

Uma rodada em seis casos não prova superioridade de gerente ou modelo. A regra só vale com metadados previamente conferidos; produzir esses metadados pode exigir trabalho humano. A simulação testa a integração, sem representar aprovação humana real. Para o cumprimento literal do item 1, inserir manifestações reais anonimizadas.
