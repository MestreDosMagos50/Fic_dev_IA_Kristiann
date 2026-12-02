# Resultado do minilab da aula 07

Execução OpenAI; consumo capturado de todas as chamadas HTTP, incluindo resumo e extração.

| Configuração | Lembrou | Entrada T1 | Meio (T7) | Fim (T14) | Entrada acumulada | Saída acumulada | USD estimado |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| A — sem memória | 0/8 | 152 | 149 | 144 | 1987 | 326 | 0.00078860 |
| B — histórico completo (teto experimental de 1000) | 8/8 | 152 | 466 | 779 | 6750 | 323 | 0.00173760 |
| C — janela de 3 execuções | 3/8 | 152 | 279 | 255 | 3967 | 384 | 0.00125420 |
| D — resumo + janela de 3 | 7/8 | 403 | 902 | 1234 | 13125 | 2118 | 0.00516660 |
| E — memórias de usuário + janela de 3 | 2/8 | 1175 | 1299 | 1272 | 18097 | 524 | 0.00424820 |

Os acertos são conferidos por identificadores e palavras normalizadas; não medem qualidade geral. No modo local, avaliam somente o simulador e o transporte de contexto do Agno.

## Crescimento e ponto de virada

Crescimento de entrada de B, por regressão: `{'intercepto': 124.54945054945057, 'crescimento_por_turno': 47.67912087912088}`.

Ponto de virada estimado (marginal = próxima chamada; acumulado = conversa inteira):

```json
{
  "disponivel": true,
  "historico_usd_por_turno": {
    "intercepto": 5.7283516483516505e-05,
    "crescimento_por_turno": 8.910769230769232e-06
  },
  "resumo_usd_medio_por_turno": 0.00036904285714285716,
  "turno_marginal_estimado": 35,
  "turno_acumulado_estimado": 69,
  "hipotese": "Histórico linear e custo médio do resumo constante; extrapolação de conversa curta, não cruzamento observado."
}
```

A extrapolação supõe histórico sem corte e resumo com custo constante. Não vale além do teto experimental de 1000 nem descreve a estratégia de produção, que adotaria teto de 15.

## Memórias retidas e necessidade

Memórias efetivamente extraídas pela configuração E deste experimento.

| Memória | Necessária? | Justificativa |
| --- | --- | --- |
| Nenhuma memória extraída nesta rodada | — | O histórico ainda pode conter dados pessoais. |

Veja `inspecao_eliminacao.json`: inventários por tabela, localização do diagnóstico desnecessário, exclusão parcial, exclusão completa e resposta após exclusão.

Resposta após excluir: Não sei seu nome completo nem o número da nota fiscal, pois esses dados não aparecem no contexto disponível.

Os inventários confirmam ausência lógica no banco antes da pergunta e após limpar a nova sessão de teste. Os relatórios contêm apenas personagens fictícios e preservam evidências; não são alcançados pela exclusão do SQLite.

## Vazamento e retenção

Veja `vazamento.json` para a resposta entregue ao segundo cidadão nas duas regras de identificação. Veja `expurgo.json` para a remoção do titular inativo há 31 dias, preservando o recente.

O expurgo usa fixtures declaradas, inclusive na execução online; é teste da rotina, não de um LLM. A ficha de decisões e a análise dos exemplos estão em `../../analise/ANALISE.txt`.
