# Conclusão e confronto com os exemplos oficiais

O ZIP confirma os mecanismos exigidos pelo minilab. A análise por arquivo e os
cuidados da adaptação estão em [analise_exemplos.md](analise_exemplos.md).
A implementação mantém o caso público próprio e não usa os JSONs do professor
como resultado do aluno.

## Resultado da execução completa

As quatro configurações foram executadas duas vezes e todas atingiram rubrica 6/6,
fidelidade 5/5 e utilidade 5/5. A variação observada das notas entre rodadas foi zero.
Isso revela saturação destes instrumentos neste caso, não equivalência universal
entre os arranjos nem comprovação de ausência de variabilidade do juiz.

A chamada única consumiu, em média, 1.021 tokens e US$ 0,0007132 estimados por nota.
A equipe estruturada consumiu 7.099,5 tokens e US$ 0,0037144 estimados: aproximadamente
6,95 vezes os tokens e 5,21 vezes o custo, sem ganho nas notas observadas.
Portanto, neste caso curto, a medição favorece a chamada única com conferência.

O erro de R$ 160.375,00 propagou-se sem questionamento. No fluxo protegido, o
guardrail recusou o campo incorreto e uma nova chamada corrigiu-o para R$ 60.375,00.
Há duas decisões do guardrail registradas: rejeição e aceitação.

Permitir delegação manteve três chamadas, elevando os tokens de 5.470 para 7.023
e o tempo de 16,099 para 16,642 segundos. A permissão por si só não obrigou consultas
adicionais. O resultado não reproduz a duplicação de chamadas do exemplo05.

## Resposta explícita ao item 14

O maior efeito absoluto no consumo entre as alterações sucessivas foi a adição
de output_pydantic: cerca de +590 tokens médios, contra -28,5 ao adicionar backstory.
Nenhuma mudança elevou fidelidade ou utilidade, pois todas as notas ficaram no teto.

**O caso não confirmou o achado da Seção 5.2:** a estrutura aumentou o consumo e
não houve ganho observado do backstory. Além de serem apenas duas rodadas, aqui
expected_output permaneceu constante; no exemplo04 ele também muda. Portanto,
os experimentos não isolam exatamente as mesmas variáveis.

## Desafio opcional — um agente, três tarefas

O desafio foi implementado e executado: um mesmo parecerista realizou as três
tarefas, mantendo o encadeamento e a saída estruturada.

| Arranjo | Chamadas | Tokens | Tempo (s) | US$ estimado | Rubrica | Fidelidade / utilidade |
|---|---:|---:|---:|---:|---:|---|
| Um agente, três tarefas — uma execução | 3 | 6.715 | 17,428 | 0,003406 | 6/6 | 5 / 5 |
| Três agentes, três tarefas — média de duas execuções | 3 | 7.099,5 | 20,309 | 0,0037144 | 6/6 | 5 / 5 |

A especialização em três perfis não trouxe ganho observado nas notas.
A diferença de consumo/tempo é apenas descritiva, pois o desafio foi executado
uma vez. O encadeamento continuou exigindo três chamadas mesmo com agente único.

## Verificação e acesso às evidências

- Nove testes locais passaram.
- Oito resultados principais completos foram conferidos com os registros HTTP.
- Os hashes do dossiê, da rubrica e do código correspondem ao manifesto prévio.
- A saída do desafio registra um agente nas três etapas.
- A chave da aula 02 não foi copiada nem aparece nos artefatos de código, dados,
  análise ou resultados.
- Resultados históricos do professor foram preservados separadamente em
  ../../exemplos_referencia/.

O relatório e o CSV estão em
[execução 20261112T181055Z](../resultados/20261112T181055Z/relatorio.md).
O total estimado desta execução completa, com juiz e desafio, foi US$ 0,114672.
As tentativas anteriores de compatibilidade permanecem em outras pastas de resultados;
elas não entram na comparação das duas rodadas completas.

A validação humana permanece obrigatória antes de assinatura, principalmente para
dotação, unidade/quantidade, execução e prorrogação documentalmente comprovada.
