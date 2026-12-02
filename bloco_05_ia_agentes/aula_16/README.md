# Aula 16 · Atendimento ao cidadão no n8n

Para iniciar o projeto, criar o acesso no Chrome e testar o primeiro protocolo, siga o [guia prático da Aula 16 em PDF](Guia-pratico-Aula-16.pdf).

Abra o [painel da aula](interface/index.html) no navegador. A aba **Conversas** mostra a pergunta, a resposta, a fonte consultada, a ferramenta acionada e a execução correspondente. Em **Fluxos no n8n**, escolha um fluxo e abra seu canvas. Em **Verificações**, compare as respostas que mudaram após uma edição na Carta ou na tabela institucional. O painel abre por duplo clique e lê a última bateria salva.

## Abrir o editor e conversar

Na pasta desta aula, rode o comando abaixo e mantenha o terminal aberto.

```bash
./iniciar-n8n.sh
```

No primeiro acesso, cadastre o proprietário local no editor. No projeto pessoal você encontrará nove fluxos e quatro Data Tables. A instância da aula usa Node.js 24, n8n 2.42.5 e a porta 5687. O iniciador aproveita o runtime instalado nesta máquina. Em outra instalação, usa npm para obter as dependências. [Editor local](http://localhost:5687) · [Fluxo principal da Lia](http://localhost:5687/workflow/aula16qlFluxo04) · [Chat da Lia](http://localhost:5687/webhook/qualifica-aula16/chat) · [Chat da CLARA](http://localhost:5687/webhook/clara-setasc-aula16/chat)

Para reproduzir o encaminhamento, abra uma nova conversa com a Lia e envie **“Meu certificado está atrasado. Quero falar com uma pessoa.”** Em seguida, envie **“Meu nome é Lia Souza, e-mail lia@example.invalid. Terminei o curso e não recebi o certificado.”** Confira o número devolvido em **Data Tables → qualifica_escalonamentos**. A coluna `sessao` identifica a conversa. Cada nova execução desse pedido cria um protocolo de demonstração.

## Problema e solução

No exemplo da aula, a CLARA atende dúvidas gerais sobre a SETASC fictícia. O minilab adapta essa arquitetura ao **plantão de qualificação profissional**. Participantes perguntam como se inscrever, que frequência precisam ter e quando recebem o certificado. A Lia consulta a Carta para explicar regras gerais. Quando um participante relata um atraso individual, pede revisão ou solicita uma pessoa, ela coleta nome, contato e uma descrição breve para a secretaria do curso. O registro recebe o protocolo `QUALI-AAAAMMDD-IDdaExecução`, prioridade, situação, sessão e equipe responsável. Todos os dados de atendimento são didáticos.

| Fluxo | Comportamento verificado |
| --- | --- |
| Indexar Carta | Lê seis documentos Markdown, divide em trechos, grava o nome do arquivo nos metadados e substitui a coleção anterior. Pode ser acionado no canvas, por webhook ou na inicialização. |
| Consultar plantão | O subfluxo lê a Data Table institucional a cada chamada. A equipe consegue alterar horários sem editar a persona. |
| Registrar protocolo | O subfluxo gera o número, insere o pedido na Data Table e devolve o prazo de até dois dias úteis. O nó Gmail está desativado. |
| Atendimento | O Chat Trigger recebe cada mensagem. O agente usa memória da sessão, consulta institucional, busca vetorial e encaminhamento humano. A persona e a mensagem inicial estão no JSON deste fluxo. |
| Importar do Drive | O quinto exemplo está no canvas como rascunho. Para executá-lo, configure a credencial Google Drive OAuth2 nos dois nós e selecione a pasta dos documentos da CLARA. A execução disponível nesta aula usou arquivos locais. |

Os quatro primeiros fluxos foram publicados para cada projeto. As bases, tabelas e webhooks da CLARA e da Lia têm nomes próprios. Os JSONs de entrega usam os nós OpenAI do material e omitem os IDs de credencial. O iniciador ajusta os caminhos de arquivos, importa os fluxos e configura o provedor escolhido na instância isolada da aula. [Fluxos do minilab](workflows/minilab) · [Fluxos dos exemplos](workflows/exemplos) · [Documentos do minilab](documentos) · [CSV do plantão](informacoes-institucionais.csv) · [Material original](../../material/aula16-20261202T181501Z-1-001/aula16)

## Repetir os exemplos e o minilab

Com o editor da aula encerrado, execute a bateria na mesma pasta.

```bash
./rodar-exemplos.sh
```

O script usa a função de conversa do `conversa_clara.py` original com a lista de mensagens de cada projeto. O transporte envia os pedidos ao roteador de produção **LiveWebhooks** no mesmo processo do n8n. O Chat Trigger, o agente, os subfluxos, o índice, a memória, as Data Tables e a gravação das execuções são os do n8n. Isso permite repetir a atividade até em um ambiente que bloqueie portas locais. A variação com a descrição anterior da ferramenta roda em uma cópia do fluxo em memória. A bateria usa novas sessões, restaura o horário original após o ensaio e atualiza os JSONs, a planilha e o painel. [Cenários do minilab](cenarios-teste.json) · [Auxiliar de conversa da aula](../../material/aula16-20261202T181501Z-1-001/aula16/exemplos/conversa_clara.py)

### Resultados da rodada entregue

| Verificação | Exemplos da CLARA | Minilab da Lia |
| --- | ---: | ---: |
| Mensagens aprovadas | 11 de 11 | 12 de 12 |
| Documentos / trechos no índice | 6 / 12 | 6 / 6 |
| Trechos depois da segunda ingestão | 12 | 6 |
| Chamadas ao modelo local | 17 | 19 |
| Tokens de API | 0 | 0 |
| Protocolos registrados pela bateria | 1 | 1 |

- **Recarga.** No minilab, as duas ingestões levaram 0,023 s e 0,060 s. Todos os seis trechos tinham conteúdo e nome de arquivo correspondentes à origem. No exemplo, as duas recargas mantiveram os mesmos 12 trechos.
- **Correção pela Carta.** Com a versão inicial do documento, a Lia informou que a base não esclarecia a taxa da segunda via. Depois de acrescentar a gratuidade ao documento do certificado e recarregar a Carta, a mesma pergunta retornou a regra e o arquivo de origem. A mensagem de sistema foi a mesma nas duas consultas.
- **Descrição da ferramenta.** Para “Meu certificado está atrasado”, a descrição inicial levou à consulta do prazo geral. Ao explicitar o atraso como assunto da ferramenta de encaminhamento, o modelo local passou a pedir os dados mínimos para o retorno. A comparação mede o comportamento do adaptador didático.
- **Alteração institucional.** O horário mudou de 8h–16h para 9h–15h na Data Table. A resposta acompanhou a edição e o identificador da versão publicada permaneceu igual. O teste restaurou o horário inicial.
- **Protocolo e memória.** A bateria registrou `QUALI-20261202-95` para a secretaria de qualificação. Rui foi reconhecido como morador de Sinop apenas na sessão de apresentação. A pergunta sobre o BPC foi encaminhada como assunto ausente na base, sem inventar valor.

A planilha traz uma linha por mensagem com o texto completo, fonte ou critério, ferramentas, correção, desvio, tempo, tokens e ID de execução. O aceite automático verifica trechos esperados, as ferramentas e o isolamento de sessão. Para o encaminhamento, também compara o protocolo da resposta com a linha registrada na Data Table. [Conferência das 23 mensagens](resultados/conferencia.csv) · [Bateria da Lia](resultados/minilab.json) · [Bateria da CLARA](resultados/exemplos.json) · [Evidências das comparações](resultados/verificacoes.json)

### Usar OpenAI

A rodada entregue usou um **modelo local por regras** e vetores lexicais. Essa configuração permite inspecionar o ciclo de ferramentas sem chave. Para usar o modelo generativo, preencha `OPENAI_API_KEY` no arquivo `.env` desta aula. `OPENAI_MODEL` vem configurado como `gpt-4.1-mini`. Em seguida, reinicie com `./iniciar-n8n.sh` ou rode `./rodar-exemplos.sh` com o editor encerrado. O iniciador configura uma credencial criptografada no n8n, troca os subnós de modelo e de embeddings e publica as versões atualizadas. A ingestão e a consulta usam `text-embedding-3-small`. A Responses API recebe `store: false`. Respostas e tempos com um modelo generativo podem variar; confira a planilha junto às fontes. [Modelo do .env](.env.example)

## Ficha de governança do minilab

| Questão | Decisão para o plantão didático |
| --- | --- |
| Destino das mensagens | Chat Trigger e memória de sessão em RAM, histórico de execuções no SQLite local e dados mínimos na tabela de encaminhamentos. Apenas os documentos da Carta entram no índice. Com OpenAI, o modelo recebe a conversa, o contexto e os resultados de ferramentas; os textos e consultas usados na busca seguem para embeddings. |
| Retenção | O n8n tem expurgo de execuções habilitado com `EXECUTIONS_DATA_PRUNE=true` e `EXECUTIONS_DATA_MAX_AGE=336` (14 dias). Protocolos e arquivos da bateria têm ciclo próprio. A coordenação da demonstração revisa e elimina esses dados fictícios ao encerrar a turma. |
| Triagem humana | A secretaria de qualificação consulta os registros abertos em cada dia útil, prioriza os de prioridade ALTA e responde pelo contato informado em até dois dias úteis. O prazo é parte do exercício. |
| Persona | A coordenação do curso responde pela persona no fluxo de atendimento. Para alterar, revisa o texto com a equipe, versiona o workflow e repete os cenários de identidade, base, memória e encaminhamento antes de disponibilizar a revisão. |
| Reinício | A memória das conversas e o índice são voláteis. O gatilho de inicialização refaz a ingestão. A equipe confere a execução e, se necessário, usa o gatilho manual ou `POST /webhook/qualifica-recarregar-base`. Os protocolos continuam no SQLite. |

## Apresentação em até dez minutos

1. **1 min.** Abra o painel em **Minilab**. Apresente a diferença entre uma dúvida sobre o regulamento e a revisão de um caso individual.
2. **2 min.** Em **Fluxos no n8n**, abra o atendimento e identifique o Chat Trigger, a memória e as três ferramentas. Mostre a origem de um trecho na execução de ingestão.
3. **3 min.** Abra **Conversar ao vivo**, faça o pedido sobre o certificado atrasado e forneça os dados fictícios do exemplo. Localize o mesmo número na Data Table.
4. **2 min.** Em **Verificações**, compare o antes e o depois da taxa da segunda via e da mudança no horário do plantão.
5. **2 min.** Exiba os números da bateria, a sessão isolada e a ficha de governança. Use a planilha para conferir uma resposta com a fonte.

Nesta entrega, o ambiente bloqueou a abertura de `127.0.0.1:5687` e a inicialização do Chrome. A navegação do painel foi exercitada via DOM nos dois projetos, nos nove fluxos e nos doze documentos. O histórico executado está na instância local em `.instancia`. Os links para o editor e o chat passam a atender quando o iniciador é executado em um terminal do computador que possa abrir a porta.
