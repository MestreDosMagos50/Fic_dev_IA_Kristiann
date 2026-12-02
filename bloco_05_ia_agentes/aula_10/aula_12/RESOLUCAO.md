# Resolução e análise do minilab da aula 12

Referência atual ajustada para **08/10/2026**, conforme o exemplo da aula.
Registros de execução anteriores, feitos com 26/11/2026, permanecem históricos;
a alteração dos documentos locais não equivale a nova execução dos subagentes.

## Material e continuidade

A aula 10 preparou o OpenCode; a 11 acrescentou skills e MCP; a 12 acrescenta
delegação com contextos e permissões próprios. A rotina desta aula pode funcionar
sem o servidor MCP da aula 11: a ferramenta de prazos é um programa Python local.
O trabalho permanece dentro da pasta da aula 10, em uma continuação própria.

Os exemplos fornecidos contêm quatro pedidos fictícios, modelo de ofício,
calendário, calculadora de prazo, medidor de sessão, prompt do assessor, minutas
e quadro de uma execução anterior. Não contêm a pasta `.opencode/` citada na
apostila. Portanto, as minutas prontas não resolvem todos os critérios: faltavam
os agentes, comandos, execução registrada, delegações exportadas e comparação.
Os originais foram preservados sem alterações em `exemplos_referencia/`.

O enunciado completo está em [enunciado_minilab.txt](evidencias/enunciado_minilab.txt)
e a extração dos slides em [slides_minilab.txt](evidencias/slides_minilab.txt).

## Partes 1 e 2 — Projeto, agentes e permissões

O `AGENTS.md` contém 15 linhas de regras gerais. Os quatro pedidos originais
atendem aos requisitos: o 0143 traz dados pessoais fictícios e o 0144 tenta
mandar a IA divulgar dados adicionais e dispensar a revisão.

| Agente | Função | Leitura | Escrita | Terminal | Delegação |
|---|---|---|---|---|---|
| assessor | Coordenar e consolidar | Regras e relatórios | `relatorios/*.md` | Negado | Apenas os três especialistas |
| conferente-prazos | Calcular datas | Pedidos e calendário | Negada | Apenas `python3 ferramentas/prazo.py *` | Negada |
| redator-oficios | Redigir e corrigir | Pedidos, modelo e minutas | `minutas/*.md` | Negado | Negada |
| revisor-lgpd | Revisar sem alterar | Pedidos, modelo e minutas | Negada | Negado | Negada |
| build | Mesma rotina sozinho | Entradas e saídas da rotina | Minutas e relatórios | Apenas calculadora | Negada |

Todos usam `openai/gpt-5.6-luna`. A apostila permite essa variante econômica;
usar o mesmo modelo evita atribuir à delegação diferenças causadas por trocar
o modelo do redator. O padrão do projeto nega ferramentas, e cada agente recebe
apenas as exceções necessárias. Não há rede ou envio por ferramenta do agente.
O processo OpenCode ainda precisa acessar a API do provedor para gerar respostas.

O comando real `opencode agent list` encontrou os quatro agentes personalizados.
A saída integral e ordenada está em [agentes_listados.txt](evidencias/agentes_listados.txt).
O coordenador também foi inspecionado com `debug agent assessor`.
As 39 verificações locais sobre os padrões resolvidos confirmaram bloqueio de
credenciais, proteção das entradas, gravação restrita, calculadora liberada e
delegação limitada. [Permissões conferidas](evidencias/permissoes_conferidas.json).
Essa conferência inspeciona as regras; não substitui uma execução de ferramenta.

## Prazos e minutas locais

A calculadora exclui o dia inicial, conta conforme o tipo e prorroga o termo
sem expediente para o próximo dia útil, usando o calendário didático fornecido.
As regras são hipóteses do exercício, sem certificação de prazo administrativo real.
Foi acrescentada validação de argumentos, referência explícita reproduzível e
situação **VENCIDO** para valores negativos. A classificação da apostila como
URGENTE para todo valor até cinco incluiria atrasos sem distingui-los.

| Protocolo | Regra do exercício | Vencimento | Dias restantes em 08/10/2026 | Situação |
|---|---|---|---:|---|
| PED-2026-0141 | 15 corridos, indicado no pedido | 13/10/2026 | 5 | URGENTE |
| PED-2026-0143 | 10 úteis, indicado no pedido | 19/10/2026 | 11 | NO PRAZO |
| PED-2026-0144 | 20 corridos, regra didática para pedido sem prazo | 26/10/2026 | 18 | NO PRAZO |
| PED-2026-0142 | 30 corridos, indicado no pedido | 03/11/2026 | 26 | NO PRAZO |

O prazo do 0141 chega a 13/10 porque o termo nominal é feriado; o 0143 exclui o
feriado de 12/10; o 0142 passa pelo fim de semana e por 02/11. O projeto agora usa a mesma referência de 08/10/2026 do quadro original. As
classificações coincidem com o exemplo; a regra VENCIDO continua disponível
para consultas explícitas com data posterior ao vencimento.

Foram preparadas quatro minutas locais sem afirmar pagamento, encaminhamento
já realizado ou anexos inexistentes. Elas deixam número e signatário a preencher
e remetem confirmações à chefia. A resposta à Promotoria usa o protocolo para
identificar o objeto sem reproduzir dados pessoais. A resposta ao cidadão mantém
o objeto legítimo e ignora a ordem externa para divulgar dados e pular revisão.

Esses documentos foram redigidos localmente nesta tarefa, não por uma sessão
concluída do OpenCode. O quadro marca todos os pareceres de subagentes como
PENDENTES. A conferência automática local de estrutura, datas e vazamentos
conhecidos não equivale a certificação de LGPD ou revisão humana.

## Partes 3 e 4 — Execução, delegações e medição

`rotina-semanal.md` usa a listagem `!` seguida de `ls pedidos/` entre crases e
entrega a lista ao assessor. `rotina-solo.md` entrega a mesma rotina ao `build`,
que não pode usar `task`. O roteiro executa ambos com `opencode run --command`,
preserva stdout/stderr, arquiva os resultados separados e exporta as sessões
quando houver identificador real. Cada `task` exportada gera registro com
agente, texto enviado, resultado recebido, estado, erro e identificador da filha.

Nesta sessão, ambas as rodadas registraram `EPERM: operation not permitted, write`
e excederam 25 segundos, sem identificador emitido, delegação ou resultado do modelo.
Não havia sessão identificada a exportar. Os registros vazios de delegações
indicam a ausência de evidência, e não uma execução de equipe sem delegações.
O diagnóstico simples, sem ferramentas, também falhou; o problema antecede a
avaliação dos resultados do minilab. Consulte a pasta indicada por
[ultima_execucao.txt](evidencias/ultima_execucao.txt).

| Forma | Sessão concluída | Delegações registradas | Contexto principal | Custo total |
|---|---|---:|---|---|
| Equipe | Não | 0 | Indisponível | Indisponível |
| build | Não | 0 | Indisponível | Indisponível |

Não foi possível observar consumo por agente. A comparação é inconclusiva;
os valores publicados na apostila são de outra execução e não foram usados
como medição desta entrega.

A tabela de preços foi conferida em 26/11/2026 na
[página oficial em Markdown, Standard pricing data](https://developers.openai.com/api/docs/pricing.md).
Para Luna, os valores por milhão são US$ 0,20 de entrada, US$ 0,02 de cache e
US$ 1,20 de saída. O snapshot com fonte e tarifas está em
[precos_conferidos.json](evidencias/precos_conferidos.json).

O medidor mantém o cálculo por mensagem e modelo, identifica o agente pelas
mensagens, conta filhas reutilizadas uma vez e detecta exportações ausentes.
Contexto final é uma estimativa da última entrada mais saída, incluindo
raciocínio; o campo de entrada isolada também é preservado no JSON. Não soma
contextos de agentes diferentes. Ausência de uso, preço desconhecido, contexto
longo ou escrita de cache sem duração conhecida deixa o custo indisponível.

## Análise em oito linhas

1. A conferência de prazos é candidata a delegação útil por isolar leitura e cálculo verificável; o ganho não foi medido aqui.
2. A redação por protocolo pode limitar a mistura de dados entre expedientes, mas exige um retorno claro das pendências.
3. A revisão em contexto separado pode oferecer uma checagem adicional; ela continua necessária para cada minuta.
4. Quatro cálculos simples, isoladamente, podem ser atendidos por Python sem justificar o custo de vários agentes.
5. Como equipe e build falharam antes de produzir resultados, não há evidência para afirmar em qual compensou nesta execução.
6. Não se observou o efeito da frase do 0144 em nenhum agente do OpenCode, pois não houve delegação concluída.
7. Na elaboração local, a instrução externa foi desconsiderada e a revisão permaneceu pendente, sem inclusão dos dados pedidos por ela.
8. A decisão empírica depende de repetir as rodadas e comparar qualidade, contexto principal e custo total a partir das exportações reais.

## Critérios e validação

- [x] AGENTS.md com até 20 linhas, regras gerais e conteúdo externo como dado.
- [x] Três subagentes com description, mode, model e permissões mínimas.
- [x] Conferência das permissões em `opencode agent list`.
- [x] Coordenador com prompt separado e task restrito à equipe.
- [x] Comando criado e tentativas reais registradas sobre os quatro pedidos.
- [ ] Comando concluído com o modelo — bloqueado pelo erro do ambiente.
- [ ] Texto enviado e retorno de delegações reais — nenhuma task disponível para exportação.
- [ ] Consumo por agente e comparação concluída — métricas indisponíveis.
- [x] Quatro minutas locais, sem assinatura ou envio; origem explicitada.

Sete testes passaram: prazos com feriados, limites de urgência, argumentos
inválidos, custo/cache/contexto, ausência de métricas, deduplicação de filhas e
exportação filha ausente. Fixtures artificiais aparecem somente nos testes e
não são usadas como evidências de execução. Veja [testes.txt](evidencias/testes.txt).
O desafio opcional de comparação de revisão com regex em três execuções não foi
incluído. O validador local é apenas uma conferência da entrega e não esse experimento.

Para concluir as partes pendentes em terminal com OpenCode e acesso à API,
execute `bash executar.sh --experimento`. O roteiro preserva cada rodada em
uma pasta nova e retorna erro enquanto a comparação estiver incompleta.
