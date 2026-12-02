# Aula 15 · Fechamento da frequência regional

[Abra o painel da aula](interface/index.html) para comparar o primeiro fechamento de setembro com o resultado após a entrega de Barra do Garças. Clique no nome de uma unidade para ver as linhas conferidas, os servidores sinalizados e o texto do lembrete. A aba **Reprocessamento** mostra as seis execuções. O painel lê as medições salvas e abre por duplo clique.

## Abrir os fluxos no n8n

Na pasta desta aula, execute o comando e deixe o terminal aberto.

```bash
./iniciar-n8n.sh
```

Abra [o editor local](http://localhost:5685). No primeiro acesso, cadastre o proprietário da instância. O projeto pessoal já contém os três fluxos e as quatro Data tables.

| Fluxo | Agenda em Cuiabá | O que observar |
| --- | --- | --- |
| [Consolidação mensal](http://localhost:5685/workflow/aula15Mensal0001) | Dia 3 às 7h | Na aba **Executions**, abra a primeira rodada e selecione **Ler planilha da unidade**, **Juntar planilhas** e **Gravar histórico do mês**. |
| [Lembrete semanal](http://localhost:5685/workflow/aula15Semanal002) | Segunda às 8h | **Texto do lembrete** contém um rascunho por unidade com pendências abertas. |
| [Backup diário](http://localhost:5685/workflow/aula15Backup0003) | Todos os dias às 23h | **Listar workflows** consulta a API desta instância. **Gravar backup** substitui o arquivo JSON do dia. |

Para repetir o fechamento no canvas, selecione **Testar com os dados da aula** e clique em **Execute workflow**. O teste usa setembro de 2026. O gatilho de produção usa o mês anterior ao disparo. A instância entregue está no estado da última rodada, com as cinco planilhas em disco e Barra do Garças resolvida. Os fluxos ficaram despublicados ao fim do ensaio. Os dois nós de e-mail estão desativados.

O iniciador usa n8n 2.42.5 e Node.js 24. Ele aproveita a instalação disponível nesta máquina e, em outra máquina com Node.js e npm, instala a versão necessária no primeiro uso. A instância fica em `.instancia/editor`. As planilhas de trabalho, os relatórios e as cópias diárias ficam em `.arquivos`. Os JSONs para importação manual estão em [workflows](workflows). O iniciador recalcula os caminhos absolutos para uma instalação nova.

## Problema e solução

A coordenadoria recebe arquivos com cinco origens. Cuiabá e Barra do Garças usam CSV com ponto e vírgula e UTF-8. Rondonópolis usa vírgula, UTF-8 e situações por extenso. Sinop envia XLSX. Cáceres usa CSV com ponto e vírgula e Latin-1. O cadastro orienta a leitura de cada arquivo. A consolidação uniformiza cabeçalhos, datas, situações e nomes, confronta os dias registrados com os 21 dias úteis da competência e sinaliza quem acumulou pelo menos três faltas injustificadas.

O histórico usa **Upsert** com as duas condições `mes_ref` e `matricula`. Para cada pendência, o fluxo testa **If Row Does Not Exist** pela chave do mês, unidade e ocorrência antes de inserir. A baixa é uma decisão da coordenadoria. O desafio opcional também foi implementado. A Data table **feriados** contém datas ISO e o fluxo lê o calendário antes de consultar as unidades.

### Resultados do minilab

| Verificação | Primeiro fechamento | Após a chegada e a baixa |
| --- | ---: | ---: |
| Arquivos lidos / unidades sem arquivo | 4 / 1 | 5 / 0 |
| Itens em Juntar planilhas | 505 | 631 |
| Registros válidos / descartados | 502 / 3 | 628 / 3 |
| Servidores no histórico com Upsert | 24 | 30 |
| Servidores sinalizados | 5 | 7 |
| Pendências abertas / resolvidas | 4 / 0 | 3 / 1 |
| Unidades com lembrete | 3 | 2 |

1. **Preparação.** O exemplo `criar_tabelas.py` foi executado duas vezes sobre a API da instância. Na primeira execução, criou três tabelas e carregou cinco unidades. Na segunda, encontrou os mesmos três IDs e o cadastro preenchido. A tabela adicional de feriados foi criada na preparação seguinte. [Registro das duas execuções](resultados/cadastro.txt)
2. **Consolidação.** O primeiro fechamento identificou a duplicata de Sinop na linha 128 e dois problemas em Cáceres, matrícula vazia na linha 14 e data fora do mês na linha 42. A quarta pendência foi a ausência da planilha de Barra do Garças. Os totais, os sinalizados e as linhas descartadas podem ser conferidos nos relatórios. [Primeiro fechamento](resultados/relatorio-inicial.md) · [Fechamento final](resultados/relatorio-final.md)
3. **Idempotência.** Dois Inserts deixaram 24 e 48 linhas. Depois da limpeza do histórico de teste, dois Upserts deixaram 24 e 24 com os mesmos IDs na repetição. A planilha atrasada acrescentou seis servidores. A quarta pendência continuou no histórico até a baixa manual de Barra do Garças, que o reprocessamento preservou. As durações medidas e os tokens por rodada estão no painel e no registro. [Seis rodadas](resultados/rodadas.json)
4. **Agendamento.** O cron mensal é `0 7 3 * *`, com fuso `America/Cuiaba`. Somente o dia do mês é restrito, portanto a regra do “ou” com o dia da semana não introduz disparos extras. O cron temporário do lembrete foi publicado para o minuto seguinte. O n8n registrou a execução em modo `trigger`. Depois, o lembrete foi despublicado e voltou para segunda às 8h. [Registro do agendamento](resultados/agendamento-e-backup.json)
5. **Backup.** Durante o teste havia um fluxo publicado e dois rascunhos. A consulta sem filtro retornou três fluxos. Adicionar **Return Only Published Workflows** e desligá-lo envia `active=false`, o que retornou os dois rascunhos. O arquivo diário de trabalho foi gerado novamente com todos os fluxos após restaurar a agenda. [Backup sem filtro](resultados/backup-completo.json) · [Backup dos rascunhos](resultados/backup-rascunhos.json)

### Resumo com OpenAI

As execuções entregues produziram o parágrafo de resumo no próprio n8n a partir das contagens verificadas, com zero tokens. Para usar o nó OpenAI do material, preencha `OPENAI_API_KEY` no arquivo `.env` desta aula. `OPENAI_MODEL` permite selecionar um modelo disponível na conta. Com o editor parado, rode o comando abaixo e reexecute a consolidação. A opção atualiza os nós **Resumo do mês** e **Montar relatório** no fluxo existente e cadastra a credencial criptografada do n8n. O relatório passa a registrar o modelo e o consumo informado pela API.

```bash
./iniciar-n8n.sh --configurar-ia
```

### Ficha de governança

| Pergunta | Decisão da rotina |
| --- | --- |
| Quais dados e onde? | As planilhas e a Data table mensal contêm nome, matrícula, unidade, presenças, faltas e contagem de atestados. O cadastro e as pendências guardam contato funcional. O relatório local identifica apenas os sinalizados na seção nominal. |
| Por quanto tempo? | A instância configura expurgo das execuções após 336 horas (14 dias). Os arquivos de trabalho, relatórios e Data tables têm retenção própria, a definir pela coordenadoria. As evidências didáticas salvas em `resultados` permanecem na pasta da aula. |
| O que vai ao provedor? | No modo local, nenhum dado. Com a opção OpenAI, seguem competência, dias úteis, contagens e situação agregada de cada unidade. O pedido usa `store: false`. |
| Quem revisa e envia? | A equipe de Gestão de Pessoas confere os totais, o parágrafo e a relação nominal antes de liberar o relatório à chefia. |
| Quem resolve? | A unidade corrige ou entrega a planilha. A coordenadoria confere e muda `situacao` para `resolvida` na Data table de pendências. |

### Conferência do parágrafo fornecido na aula

O [relatório de referência](../../material/aula15-20261201T175905Z-1-001/aula15/exemplos/exemplo-saida/relatorio_2026-09.md) contém o parágrafo produzido por modelo no material. A primeira execução local reproduziu os números citados nele. Foram 21 dias úteis e 505 leituras, com 502 registros válidos e três descartes. Cuiabá teve 12 faltas e três sinalizados. Rondonópolis teve sete faltas e um sinalizado. Em Sinop, 127 leituras renderam 126 registros válidos, um descarte e seis faltas. Em Cáceres, foram 126 leituras, 124 válidos, dois descartes e nove faltas. A planilha de Barra do Garças estava ausente e o total sinalizado foi cinco. Os 1.150 tokens indicados no material pertencem à execução de referência.

## Como a entrega foi verificada

O processamento usou o motor, os nós, o agendador e o banco do n8n 2.42.5. O ambiente de execução impediu a abertura da porta local 5685. No ensaio, o cliente da API usou o roteador autenticado do n8n em memória e o runner JavaScript trocou mensagens locais com o broker. A baixa foi aplicada pelo serviço de Data tables usado pelo editor. É possível inspecionar as execuções gravadas ao iniciar o editor no computador. A opção de resumo local foi exercitada em todas as rodadas. Também foram exercitados, em uma cópia de teste, três cenários de entrada. Com somente o CSV de Cuiabá, foram 126 linhas válidas. Com apenas o XLSX de Sinop, foram 126 válidas e uma descartada. Com as cinco pastas vazias, o fluxo gerou um relatório com zero leituras e cinco pendências de entrega.

O [material original](../../material/aula15-20261201T175905Z-1-001/aula15) reúne o roteiro, os slides, os três fluxos, o script de preparação, as planilhas iniciais, a entrega tardia e o relatório de referência. Para atualizar o painel após substituir as medições em `resultados`, execute `python3 scripts/exportar_painel.py`.
