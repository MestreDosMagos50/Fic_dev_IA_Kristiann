# Aula 14 · Triagem de e-mails com n8n

[Abra o painel local](interface/index.html) no navegador. Ele roda direto do arquivo, sem servidor, chave ou instalação. Se o editor abrir o código-fonte, dê dois cliques em `interface/index.html` no gerenciador de arquivos ou execute `xdg-open interface/index.html` na pasta do minilab.

No painel, alterne entre **Ouvidoria SES-MT** e **Secretaria acadêmica**. Filtre a fila, abra uma mensagem e confira a classificação, a justificativa, o e-mail fictício e o rascunho quando aplicável. **Comparar fluxos** mostra o efeito da regra revisada, o desempenho registrado na aula e a estimativa de custo. **Registro de falhas** permite disparar uma falha controlada. O painel demonstra o fluxo com dados de referência e regras locais.

## Resolução

| Parte | Resultado |
| --- | --- |
| 1. Preparação | Os 12 e-mails da SES-MT resultam em 3 urgentes, 5 normais e 4 informativos na simulação. Foram preservados os valores de referência da seção 6.2. |
| 2. Leitura | A regra revisada move apenas `msg-004` de normal para urgente. `msg-007` fica normal porque o atendimento já ocorreu. `msg-012` fica informativo e pode ser vinculado ao protocolo anterior. `msg-010` fica normal, com acesso restrito pelo pedido de sigilo. |
| 3. Adaptação | A secretaria acadêmica foi escolhida como setor fictício. São 10 e-mails, com duas ambiguidades em `acad-007` e `acad-008`, um dado pessoal sensível em `acad-004` e um pedido de sigilo em `acad-009`. Os critérios e unidades estão em [cenarios.json](dados/cenarios.json). A referência tem 2 urgentes, 6 normais e 2 informativos. |
| 4. Text Classifier | A variante nativa está pronta para importação. Na simulação acadêmica, a variante local manda `acad-008` para revisão manual, pois a mensagem usa “urgente” sem prazo. O núcleo a coloca em normal e orienta confirmar o prazo. |
| 5. Falhas | O painel registra uma falha local. O workflow nativo usa Webhook, Stop And Error e um workflow separado com Error Trigger. |
| 6. Gmail e Sheets | O workflow de teste está preparado para configuração. A validação com uma caixa Gmail depende de OAuth e de uma planilha de teste. |
| 7. Governança | A ficha está na interface e no fim deste documento. |
| Desafio | O campo `sigilo_denuncia` faz o registro omitir o remetente e restringir o assunto. O fluxo do Gmail pula o rascunho nesses casos. |

A execução no n8n ficou pendente. O ambiente bloqueou acesso ao Docker e à rede para a API da OpenAI. A parte do Google depende de uma conta de teste autorizada.

## Executar no n8n

Para iniciar uma instância local separada para a Aula 14, rode `bash iniciar-n8n.sh` na pasta do minilab. O script usa o n8n 2.42.5 com Node.js 24. Em máquinas com Node.js 22, ele baixa o Node.js 24 e o npm para a pasta de dados da aula no primeiro uso. Quando o terminal mostrar que o editor está pronto, abra `http://localhost:5680` e crie sua conta no primeiro acesso. Mantenha o terminal aberto enquanto usar o editor.

O material da Aula 14 usa a versão 2.42.5. Abra uma instância do n8n compatível e siga estes passos no mesmo projeto.

1. Na aba **Data tables**, crie `triagem_ouvidoria` e `triagem_falhas` com as colunas e tipos de [data-tables.json](workflows/data-tables.json). Use o tipo de data para `recebido_em` e `ocorrido_em`, e o tipo booleano para `dado_sensivel` e `sigilo_denuncia`.
2. Importe [SES-MT original](workflows/01-ses-original.json), [SES-MT revisado](workflows/01-ses-revisado.json), [núcleo acadêmico](workflows/01-secretaria.json) e [Text Classifier acadêmico](workflows/04-text-classifier-academico.json). A [variante SES-MT](workflows/04-text-classifier-ses.json) também está disponível. No nó **Registrar triagem**, selecione a Data table criada na interface do n8n para vincular o ID local e confira o mapeamento das colunas.
3. Nos nós **Classificar e-mail** e **OpenAI Chat Model**, selecione uma credencial OpenAI. Use o valor de `OPENAI_API_KEY` do `aula_02/mini_lab/.env` do Bloco 05 diretamente na credencial do n8n. O modelo configurado é `gpt-5.6-luna`.
4. Execute os fluxos e confira os resultados em **Reunir classificação**, nas saídas do **Switch** e nas tabelas. Compare os lotes original e revisado por `mensagem_id`. Cada execução do núcleo insere um lote na mesma tabela, então duas rodadas SES-MT geram 24 linhas.

### Medição

O material mediu 26,9 s no nó OpenAI, com 6.972 tokens de entrada e 1.254 de saída. O Text Classifier levou 7,5 s e registrou estimativas de aproximadamente 7.500 tokens de entrada e 290 de saída. Os resultados referem-se aos 12 e-mails da SES-MT. A comparação acadêmica real deve usar duas execuções com os mesmos dez e-mails.

Para extrair os tempos e comparar as filas, salve o JSON de cada execução da API do n8n em `GET /api/v1/executions/{id}?includeData=true`, usando o cabeçalho `X-N8N-API-KEY`. Rode na pasta do minilab:

```bash
python3 medir.py nucleo-academico.json --volume-mensal 660
python3 medir.py variante-academica.json --volume-mensal 660
```

A saída bruta do núcleo mantém `usage` para medição. O relatório deixa tokens e custo como `null` se os dados não estiverem completos. No Text Classifier, confira também a execução do nó **OpenAI Chat Model**. O preço usado é US$ 0,20 por milhão de tokens de entrada e US$ 1,20 por milhão de saída, sem desconto de cache. Usando a média do núcleo SES-MT como referência, 660 mensagens por mês, hipótese de 30 por dia útil em 22 dias, custariam cerca de US$ 0,16. Para a caixa de 200 por dia do material, 6.000 mensagens em 30 dias custariam cerca de US$ 1,45. [Preço do GPT-5.6 Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna)

### Testar o registro de falhas

1. Importe [registro de falhas](workflows/03-registro-de-falhas.json), selecione `triagem_falhas` no nó **Registrar falha** e publique.
2. Importe [simulação de falha](workflows/05-simulacao-de-falha.json), selecione **Registro de falhas da triagem** em **Settings → Error Workflow** e publique. O nó Stop And Error gera a falha localmente sem chamar um modelo.
3. Use a URL de produção exibida no Webhook. Para uma instalação local padrão, o comando é:

   ```bash
   curl -X POST http://localhost:5678/webhook/aula14-simulacao-falha
   ```

4. Em `triagem_falhas`, confira o workflow, o nó **Parar com erro** e abra a execução pela URL registrada. Use o Webhook publicado para disparar o Error Trigger. [Tratamento de falhas no n8n](https://docs.n8n.io/flow-logic/error-handling/)

### Configurar Gmail e Sheets para teste

1. No Google Cloud, crie um projeto em modo **Testing**, adicione a conta de teste como usuária e habilite Gmail API, Google Sheets API e Google Drive API. Crie um cliente OAuth para aplicativo Web e copie a URL de callback exibida na credencial do n8n. [OAuth do Google no n8n](https://docs.n8n.io/integrations/builtin/credentials/google/oauth-single-service/)
2. Importe [Gmail e Sheets](workflows/02-gmail-sheets-teste.json). Associe as credenciais de OpenAI, Gmail OAuth2 e Google Sheets OAuth2, e selecione o workflow de erro em **Settings**.
3. Crie uma aba **Triagem** com o [cabeçalho CSV](workflows/planilha-triagem.csv). Selecione a planilha no nó de registro. Crie os quatro rótulos de prioridade, substitua os valores `Label_ID_*` nos nós de resposta e configure o destinatário de teste do aviso ao plantão.
4. Publique usando a caixa de teste e envie três mensagens fictícias, uma de cada prioridade. Confira as linhas na planilha, os rótulos e os rascunhos. Na fila urgente, confira o aviso interno. A resposta ao cidadão depende de revisão e envio manual. Depois do ensaio, desative o gatilho da caixa de teste.

## Ficha de governança

- **Dados sensíveis.** Laudos, diagnósticos e pedidos de adaptação vinculados a estudantes.
- **Provedor.** O laboratório usa dados fictícios. O envio de dados reais depende de avaliação institucional da hipótese de tratamento aplicável pelo art. 11, da finalidade, do contrato e da minimização. [Lei nº 13.709/2018](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709.htm)
- **Retenção.** Proposta de até sete dias para execuções com falha. Configure `EXECUTIONS_DATA_PRUNE=true` e `EXECUTIONS_DATA_MAX_AGE=168` na instância de teste. O workflow Gmail descarta execuções de produção bem-sucedidas. [Retenção no n8n](https://docs.n8n.io/hosting/scaling/execution-data/)
- **Revisão.** A Secretaria revisa NORMAL diariamente. O responsável pela triagem assume a revisão manual e encaminha denúncias sigilosas à Ouvidoria pelo canal restrito.
- **Rascunhos.** O responsável pelo atendimento revisa e envia. Denúncias sigilosas seguem pelo canal restrito.

Para regenerar os arquivos de demonstração a partir do material e dos dados do minilab, execute `python3 gerar.py`.
