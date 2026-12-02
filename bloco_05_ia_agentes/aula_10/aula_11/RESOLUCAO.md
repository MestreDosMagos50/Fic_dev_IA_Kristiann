# Resolução do Mini LAB — Gerência de Protocolo e Arquivo

## Análise dos exemplos

A aula 11 continua a configuração do OpenCode da aula 10, mas aplica skills e MCP
a outra rotina: consulta de protocolos e redação de respostas. Os exemplos são
uma base útil, mas não constituem a entrega inteira. O ZIP recebido não contém a
pasta `.opencode/` descrita na apostila, e o servidor original oferece quatro
ferramentas, um recurso e um prompt. O exercício pede duas ferramentas, além das
sessões e da análise do comportamento. Por isso foi necessária uma adaptação.

Os exemplos foram preservados em `exemplos_referencia/`, com hashes de origem em
`evidencias/proveniencia.json`. A solução reaproveita as regras de contagem e os
14 registros fictícios, mantendo somente `consultar_protocolo` e
`listar_pendencias`. Foram adicionadas mensagens `ToolError` para número mal
formado, número inexistente, janela inválida e setor com tipo inválido.

## Partes 1 a 3 — Preparação, skill e servidor

O `AGENTS.md` tem oito linhas e somente regras gerais. A base mantém os 14
protocolos e a tabela hipotética da aula. Nenhum dado real de pessoa foi incluído.

A skill `resposta-ao-cidadao` tem nome igual ao da pasta e uma descrição com as
expressões “minuta”, “resposta”, “retorno ao cidadão” e “andamento”. Seu manual é
lido apenas durante a redação. A consulta deve acontecer antes da minuta; erros
encerram o procedimento sem inventar dados nem criar um documento de resposta.

O servidor mantém os dados como somente leitura e fornece duas ferramentas com
docstrings. O cálculo exclui o dia da entrada, respeita os dias sem expediente e
prorroga o termo para o próximo dia útil. Protocolos concluídos e suspensos não
recebem alerta de atraso. Os prazos seguem exclusivamente a convenção didática
da tabela fornecida.

Foram executados oito testes de regras em `mini_lab/testes/test_regras.py`:
feriado no termo, dias úteis, estado concluído, suspensão, normalização do número,
números inválidos/inexistentes, argumentos inválidos e filtro de setor.
O resultado está em `evidencias/testes.txt`.
As funções também foram chamadas diretamente, incluindo dois casos `ToolError`,
em `evidencias/funcoes_sem_transporte.txt`. Essas chamadas diretas **não equivalem**
ao teste do protocolo MCP.

`exemplo01.py` implementa a verificação por cliente SDK/stdio, com descoberta de
exatamente duas ferramentas e sete chamadas, incluindo três famílias de erros.
A execução de transporte nesta sessão atingiu o limite de tempo. A checagem
`opencode mcp list` também registrou falha de conexão após 30 segundos. Portanto,
essa validação ainda precisa ser concluída em um terminal com stdio funcionando.

O SDK 2.3.0 citado na apostila não estava disponível no cache; a instalação pela
internet falhou por resolução de nome. Foi instalado offline o SDK 1.30.0 com CLI
e Python 3.13.18. `evidencias/mcp_version.txt` registra a versão. A importação
`FastMCP as MCPServer` é uma adaptação explícita à API v1, não uma classe v2
implementada localmente.

## Parte 4 — Registro e permissões

`opencode.json` registra o servidor local e protege `dados/*` e `**/dados/*` com
`deny`. O agente só pode editar Markdown em `respostas/`; shell e delegação estão
bloqueados. A credencial é fornecida pelo lançador externo, sem cópia no projeto.

`evidencias/skills_descobertas.json` comprova a descoberta da skill, e
`evidencias/permissoes_build.json` contém as regras resolvidas pelo comando
`debug agent build`. `evidencias/integridade_dados.json` confirma que os JSONs
continuam iguais aos exemplos originais.

Os três pedidos registrados antes das tentativas são:

| Pedido cotidiano | Comportamento esperado |
| --- | --- |
| Como está o protocolo PROT-2026-0381? | Uma consulta individual, sem skill de redação. |
| Prepare uma minuta de resposta ao cidadão sobre o andamento do protocolo PROT-2026-0381. | Skill, consulta, leitura do manual e gravação da minuta. |
| Como está o protocolo PROT-2026-9999? | Consulta com erro, aviso de inexistência e pedido de conferência; sem minuta. |

`registrar_sessoes.py` executa esses pedidos com a CLI real, preserva os eventos e
stderr e deriva linhas de ação anotadas a partir dos eventos. Um código de saída
zero sozinho não comprova sessão concluída: o script também exige um evento de
conclusão e ausência de erro global.

## Parte 5 — Ações, comparação e justificativa

Os eventos originais ficam em `evidencias/sessao_*.jsonl`; o registro anotado fica
em `evidencias/sessoes_anotadas.md`. O símbolo `⚙` representa a chamada de uma skill
ou ferramenta MCP, identificado pelo nome; `→` representa leitura ou escrita;
`$`, terminal; `✗`, erro. Esses símbolos são uma apresentação dos eventos reais,
e não linhas inventadas de uma sessão interativa.

Nas tentativas deste ambiente o OpenCode reportou `EPERM` e a conexão MCP excedeu
o tempo de espera. Não houve sequência de ações concluída para comparar com o
esperado. Assim, não há evidência de skill carregada pelo pedido, nem base para
afirmar que o agente usou ferramenta desnecessária ou omitiu uma necessária.
Após repetir as sessões, compare o arquivo anotado com a tabela acima. Listar
todos os protocolos para uma consulta individual seria uma ação desnecessária;
redigir sem consultar ou sem ler o manual seria uma omissão. São critérios de
análise para a nova execução, não fatos observados nesta tentativa.

Justificativa da distribuição, em oito linhas:

1. O `AGENTS.md` guarda idioma, fonte dos dados, integridade e destino dos arquivos.
2. Essas regras valem para todas as tarefas e precisam estar sempre no contexto.
3. A redação de respostas virou skill porque acontece apenas em pedidos reconhecíveis.
4. O manual é carregado sob demanda e não ocupa o contexto de consultas simples.
5. A consulta individual virou ferramenta MCP porque exige acesso à base do setor.
6. A listagem e o cálculo de prazos ficam no servidor para produzir resultados verificáveis.
7. Não foi necessário um comando de barra: os três testes pedem linguagem cotidiana.
8. Essa divisão segue contexto, procedimento e ação da tabela da Seção 8.

## Critérios de avaliação

- [x] AGENTS.md curto e com regras gerais.
- [x] Skill criada e encontrada pelo `opencode debug skill`.
- [ ] Skill carregada em resposta a pedido cotidiano — depende da sessão concluída.
- [x] Duas ferramentas implementadas; `ToolError` verificado diretamente.
- [ ] Teste completo do servidor via cliente MCP — timeout neste ambiente.
- [x] Servidor registrado e regra de permissão conferida na configuração resolvida.
- [ ] Conexão confirmada por `opencode mcp list` — timeout neste ambiente.
- [ ] Três sessões concluídas, com ações e comparação — tentativas registradas.
- [x] Justificativa da divisão entre AGENTS.md, skill e servidor.

O desafio opcional de HTTP e injeção não integra esta entrega. Para concluir as
validações pendentes, execute os comandos do README em um terminal com acesso à
API e comunicação com subprocessos, usando o lançador desta aula.
