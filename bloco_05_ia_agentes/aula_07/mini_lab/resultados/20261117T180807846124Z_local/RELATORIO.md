# Resultado do minilab da aula 07

Modo local: Agno e SQLite reais; respostas determinísticas de teste. Não há medição de LLM, tokens ou dólares.

| Configuração | Lembrou | Entrada T1 | Meio (T7) | Fim (T14) | Entrada acumulada | Saída acumulada | USD estimado |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A — sem memória | 0/8 | não medido | não medido | não medido | não medido | não medido | não medido |
| B — histórico completo (teto experimental de 1000) | 8/8 | não medido | não medido | não medido | não medido | não medido | não medido |
| C — janela de 3 execuções | 1/8 | não medido | não medido | não medido | não medido | não medido | não medido |

Os acertos são conferidos por identificadores e palavras normalizadas; não medem qualidade geral. No modo local, avaliam somente o simulador e o transporte de contexto do Agno.

## Crescimento e ponto de virada

Pendente de execução com API: nenhuma contagem artificial foi usada para preencher custos ou estimar o cruzamento. Os números do professor estão preservados separadamente em exemplos_referencia/.

## Memórias retidas e necessidade

Fixture inserida explicitamente para testar inspeção/exclusão; não foi extraída por um modelo.

| Memória | Necessária? | Justificativa |
| --- | --- | --- |
| Ana Ribeiro informou a nota NF-8841 e o protocolo COMP-2026-071. | sim, revisar | Relevância aparente ao atendimento; classificação didática a revisar. |
| A requerente faz tratamento neurológico por enxaqueca crônica. | não | Diagnóstico de saúde excede a conferência de compras; remover a memória inteira ou revisar o trecho. |

Veja `inspecao_eliminacao.json`: inventários por tabela, localização do diagnóstico desnecessário, exclusão parcial, exclusão completa e resposta após exclusão.

Resposta após excluir: Não sei; essa informação não está disponível no contexto.

Os inventários confirmam ausência lógica no banco antes da pergunta e após limpar a nova sessão de teste. Os relatórios contêm apenas personagens fictícios e preservam evidências; não são alcançados pela exclusão do SQLite.

## Vazamento e retenção

Veja `vazamento.json` para a resposta entregue ao segundo cidadão nas duas regras de identificação. Veja `expurgo.json` para a remoção do titular inativo há 31 dias, preservando o recente.

O expurgo usa fixtures declaradas, inclusive na execução online; é teste da rotina, não de um LLM. A ficha de decisões e a análise dos exemplos estão em `../../analise/ANALISE.txt`.
