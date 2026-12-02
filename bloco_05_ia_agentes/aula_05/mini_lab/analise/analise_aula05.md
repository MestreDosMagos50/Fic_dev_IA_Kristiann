# Análise do PDF e solução proposta

O PDF tem 18 páginas. O Mini LAB está nas páginas 15–17 e pede 15 itens,
além do desafio opcional. A mudança em relação à aula 04 é decidir a ordem e
o responsável pelo trabalho conforme as informações descobertas no percurso.

## O que a aula ensina

No processo sequencial, os responsáveis e a ordem das tarefas já são conhecidos.
Na hierarquia, o gerente escolhe os especialistas; por isso as tarefas não
recebem `agent` na construção. O gerente automático é criado com `manager_llm`,
enquanto `manager_agent` permite explicitar a regra de distribuição. O gerente
personalizado não entra na lista de especialistas.

O Flow controla o percurso por métodos e eventos. `@start` marca as partidas;
`@router` escolhe o rótulo; `@listen` reage ao resultado. `and_` sincroniza
dependências e `or_` reúne caminhos alternativos. O estado tipado guarda o
protocolo, a classificação, a resposta e as evidências da execução.

Uma Crew pode ocupar uma etapa do Flow: o caminho continua sendo decidido pelo
Flow, enquanto a equipe resolve uma etapa com divisão de trabalho. Isso permite
combinar uma sequência interna conhecida com um percurso externo condicional.

O parecer humano tem efeitos no processo. `human_feedback` transforma o parecer
em aprovação ou ajuste e permite repetir a redação. `human_input` seria mais
simples para corrigir uma tarefa dentro de uma equipe. Para a assinatura de uma
resposta restritiva, a decisão de aprovar é uma etapa própria, portanto o recurso
do Flow representa melhor o problema.

## Adaptação ao setor escolhido

Compras e gestão documental mantém a continuidade temática da aula 04. Há três
especialistas: atendimento documental, conformidade documental e suporte de
sistemas. Cada história delimita o que o agente faz e o que não pode presumir.
Os seis relatos são fictícios, dois por área, e o gabarito é retirado da entrada
dos agentes. O hash dos dados e uma cópia do arquivo são registrados antes de
executar qualquer modelo.

Na rotina documental, os três caminhos são: preparar entrega da versão pública,
preparar cópia com tarja e preparar resposta restritiva para assinatura. A
classificação utiliza fatos do acervo previamente conferidos. A regra didática
prioriza restrição formal, depois dados pessoais e depois publicidade. Ela
encaminha metadados insuficientes para revisão, sem presumir acesso autorizado.

O ramo restritivo concentra o trabalho: análise de conformidade seguida de
redação. A equipe recebe texto, metadados, protocolo e orientação do revisor por
`inputs`; a segunda tarefa recebe a análise pelo `context`. Cada revisão guarda
seu próprio `token_usage`. A resposta aprovada preserva o texto efetivamente
mostrado ao revisor, sem reescrita posterior.

O histórico do parecer é copiado explicitamente para `Pedido.pareceres`.
`human_feedback_history` pertence ao runtime, e confiar apenas nesse atributo
não garante que `load_state` o encontre. O teste de retomada cria uma nova
instância após cada pausa e confirma os dois pareceres ao final.

## O que foi verificado

Oito testes offline passaram: prioridade da regra; exclusão de gabaritos;
construção das duas hierarquias; evento real de delegação com um LLM dublê;
rótulos e arestas do diagrama; sincronização, junção única
e isolamento; bloqueio de requisitos inválidos; pausa, ajuste com parecer vazio
e aprovação após recriar o fluxo. A equipe e a interpretação da aprovação são
dubladas no teste de retomada; ele não mede um LLM.

A demonstração offline executou os três ramos no CrewAI real, persistiu em
SQLite e confirmou a leitura do estado. No ramo restritivo, a geração da equipe
e a interpretação do parecer foram substituídas por dublês explicitamente
identificados. O resultado contém um ajuste e uma aprovação simulados, sem
chamadas à API.

Os dois diagramas interativos foram gerados por `plot` antes de `kickoff`, com
os três rótulos declarados no retorno `Literal`. O diagrama completo corresponde
ao [rascunho anterior](desenho_previo.mmd): duas partidas sincronizadas, três
ramos, laço de revisão e arquivamento por junção. O desenho básico omite a
segunda partida, a equipe e a revisão, como a Parte 3 do exercício.

Na versão instalada, o gerador omite a aresta que sai do roteador de revisão e
volta diretamente a ele. Uma etapa `registrar_ajuste` torna esse retorno explícito
no código e no desenho. Os testes conferem as duas arestas do laço. Os diagramas
finais em `diagramas/` foram gerados antes da última demonstração offline; os
diagramas da tentativa da API permanecem junto daquele registro histórico.

## Pendências de validação real

A tentativa real com `gpt-5.6-luna` falhou ao resolver o endereço da API:
`Temporary failure in name resolution`. O transporte registrou três tentativas
sem resposta HTTP bem-sucedida. Zero tokens nos registros significa ausência de
consumo reportado; não é medição do consumo de uma execução concluída. A chave
não foi copiada nem exposta.

Assim, ainda não é possível comparar as tabelas de delegação nem afirmar em
quantos casos o gerente automático consultou mais de um especialista. Também
não foi medida a diferença total de chamadas entre roteamento por modelo e por
regra. A estimativa justificável é eliminar uma chamada de classificação por
pedido, mantendo as demais etapas; a diferença total precisa ser observada.

O PDF mostra uma economia do gerente definido nos casos da aula, mas isso é
um resultado daquele experimento, e não uma garantia para estes seis casos.
O código registra os eventos para permitir conferir essa hipótese em uma nova
execução com rede disponível.

O item 1 depende de seis relatos reais anonimizados do setor do aluno. Os dados
fictícios permitem demonstrar o código, mas não cumprem literalmente essa
exigência. O parecer humano também deve ser coletado de uma pessoa: a execução
simulada não é uma assinatura real.

## Referências de implementação

Além do PDF local, foram consultadas a documentação oficial de
[Flows](https://docs.crewai.com/en/concepts/flows),
[gerente personalizado](https://docs.crewai.com/en/learn/custom-manager-agent) e
[feedback humano](https://docs.crewai.com/en/learn/human-feedback-in-flows),
em 13/11/2026. O código instalado do CrewAI 1.15.40 foi usado para conferir
assinaturas, eventos, persistência e o provider de pausa. O PDF cita 1.15.21.
