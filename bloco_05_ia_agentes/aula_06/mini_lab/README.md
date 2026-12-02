# Mini LAB da aula 06

Assistente e revisor de minutas do setor de compras e gestão documental, com ferramentas Python puras e Agno 3.0.9. Os exemplos fornecem a base; esta solução adapta o setor, completa os cinco TODO do revisor e acrescenta auditoria persistida, tratamento de falhas e conferência do texto editado.

## Abrir a interface guiada

O painel começa no modo **Demonstração sem API**, que funciona sem Agno e sem chave. A interface já tem as dependências instaladas neste computador.

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_06/mini_lab
bash abrir_painel.sh
```

Abra **http://127.0.0.1:8506** no navegador e mantenha o terminal aberto. O script cria o ambiente virtual se necessário e instala somente `requirements-interface.txt` quando faltam dependências da tela. Python 3.10 ou superior é necessário; a validação local usou Python 3.14.4. A compatibilidade completa do SDK com esse Python ainda depende da instalação do Agno.

1. Clique em **Começar exemplo guiado**. O caso Q05 já vem selecionado.
2. Use **Próxima etapa** para acompanhar protocolo → data → cálculo → resposta.
3. Clique em **Salvar esta demonstração** e consulte o registro em **5 · Resultados**.
4. Em **1 · Fontes e ferramentas**, teste processo, calendário, manual e débito com os campos do formulário.
5. Em **3 · Verificações**, compare a ordem das consultas, as descrições, a máscara de CPF e a mensagem de falha.
6. Em **4 · Revisor de minutas**, carregue M1, M2 ou M3 e clique em **Revisar**. Leia os avisos, edite a sugestão e marque a conferência para baixar.
7. Abra **Confrontar a sugestão com as faltas esperadas** para contar o que foi apontado e o que passou despercebido. A conferência pode ser salva quando todos os itens tiverem sido marcados.

A demonstração executa funções Python reais, com decisões de consulta definidas pelo roteiro e sugestões de redação preparadas. Ela não mede a escolha de ferramentas, a redação nem o consumo de um modelo. Para texto livre, use o modo OpenAI; o revisor de demonstração aceita apenas as três minutas prontas.

## Ativar OpenAI e executar os experimentos

Em outro terminal, na mesma pasta:

```bash
.venv/bin/python -m pip install -r requirements.txt
```

Depois selecione **OpenAI** na barra lateral. Em Atendimento, você pode editar a pergunta e enviar ao agente. Em Revisor, pode revisar outro texto. Em Verificações, a área **Executar as medições pedidas no minilab** permite escolher cada experimento. Essas ações podem consumir créditos.

Para executar e testar pelo terminal:

```bash
.venv/bin/python executar.py --etapa todas
.venv/bin/python -m unittest -v testes testes_painel
```

Para encerrar o painel, pressione **Ctrl+C** no terminal que o iniciou. Para mudar de porta, use `PORTA_AULA06=8507 bash abrir_painel.sh` e abra o endereço com a porta 8507.

`config.py` carrega primeiro as variáveis já exportadas, depois o `.env` local e, por último, `bloco_05_ia_agentes/aula_02/mini_lab/.env`. Não é preciso copiar a chave. `MODELO_AULA06` permite trocar o modelo indicado no material. A disponibilidade desse modelo não foi confirmada por uma chamada neste ambiente.

## As cinco perguntas e suas fontes

Mapeamento proposto para o setor didático; a frequência não foi medida em atendimentos reais.

| Pergunta recorrente proposta | Fonte que o servidor consultaria | Ferramenta |
|---|---|---|
| Em que situação está meu processo de compra? | Sistema de protocolo | `consultar_protocolo` |
| Até quando entrego a documentação após a última movimentação? | Protocolo e calendário | `consultar_protocolo` → `calcular_prazo` |
| Qual a orientação para complementar documentos? | Manual do setor | `consultar_manual_setor` |
| Qual o prazo e a data para solicitar revisão interna? | Manual e calendário | `consultar_manual_setor` → `calcular_prazo` |
| Quanto fica a devolução de um valor em atraso? | Planilha de atualização | `calcular_atualizacao_debito` |

O manual substitui a base de normas por regras **fictícias e declaradas**, adequadas ao exercício. Nenhum sistema público foi integrado. O calendário exclui o dia inicial e, em dias úteis, apenas sábados e domingos; feriados e suspensões precisam ser conferidos. A planilha usa taxas fixas simuladas, sem índice oficial.

Para executar as quatro funções sem agente, sem chave e sem dependências externas:

```bash
python3 ferramentas.py
```

## Experimentos e registros

Cada rodada cria uma pasta própria em `resultados/`; `ULTIMA_EXECUCAO.txt` aponta para a mais recente. Os JSONs guardam resposta, fontes, argumentos, resultados das ferramentas, chamadas, tokens, tempo e custo estimado. Falhas recebem mensagem padrão e consumo desconhecido fica `null`.

```bash
.venv/bin/python executar.py --etapa offline
.venv/bin/python executar.py --etapa atendimento
.venv/bin/python executar.py --etapa paralelismo
.venv/bin/python executar.py --etapa docstrings
.venv/bin/python executar.py --etapa verificacoes
.venv/bin/python executar.py --etapa minutas
```

| Etapa | O que executa | Evidência |
|---|---|---|
| `offline` | Quatro funções isoladas, dados pessoais e legibilidade das três minutas | `ferramentas_isoladas.json`, `checagem_local_minutas.json` |
| `atendimento` | Oito perguntas; checagem preliminar de trechos e fontes | `atendimento_Q*.json`, `atendimento.json`, `projecao_mensal.json` |
| `paralelismo` | Uma pergunta encadeada, 3× com paralelo e 3× sem; sem regra adicional de ordem em ambos | `paralelismo.json`, com todas as datas enviadas ao cálculo e lotes de ferramentas |
| `docstrings` | Duas descrições × duas perguntas dependentes × três repetições; mesmas funções e parâmetros | `docstrings.json` |
| `verificacoes` | Debug com CPF fictício, guardrail configurado e modelo inválido para provocar erro | `privacidade_debug.json`, `erro_api.json` |
| `minutas` | Três revisões, tempos, chamadas, consumo e planilha de confronto humano | `revisao_M*.json`, `revisoes.json`, `conferencia_minutas.csv` |

A resposta final correta não comprova a ordem: o registro verifica se o retorno do protocolo já estava disponível quando o modelo pediu o cálculo. Desligar chamadas paralelas limita o lote a uma ferramenta; a instrução e a conferência do histórico continuam necessárias para verificar a dependência.

O custo usa tokens medidos e a tarifa didática do PDF: US$ 0,20/milhão de entrada e US$ 1,20/milhão de saída para o modelo de referência. Trata-se de estimativa, sem desconto por cache nem comprovação de faturamento. Ao mudar o modelo, informe `PRECO_ENTRADA_USD_MILHAO` e `PRECO_SAIDA_USD_MILHAO`; sem ambas, o custo fica desconhecido. A projeção usa a hipótese de 200 consultas/dia × 22 dias e a média dos casos concluídos com custo conhecido. Esses volumes podem ser alterados em `auditoria.projecao`.

## Revisão e conferência

`ferramentas_redacao.py` contém o manual de **e-mail ao cidadão e despacho** e as ferramentas de manual, dados pessoais e legibilidade. `revisor.py` implementa o contrato Pydantic `Alteracao`/`Revisao`, a instrução e a função `revisar`. A aplicação mostra progresso por eventos das ferramentas, original ao lado da sugestão, justificativas e avisos.

Os padrões de CPF, RG, telefone e e-mail são pseudonimizados antes de enviar a minuta ao agente. O mapa fica em memória local; o resultado restaura esses dados para o servidor decidir sua necessidade. A revisão é recusada se o modelo omitir um marcador. Esses padrões não identificam todos os dados pessoais, como nomes e endereços. Os registros persistidos passam por máscara adicional.

Um agente novo é criado por envio, sem banco, histórico ou cache compartilhado. Debug e telemetria ficam desligados no atendimento normal. O experimento de debug usa apenas CPF fictício e grava os indicadores de presença, sem persistir o log bruto. Na etapa de verificações, o modelo inválido só comprova erro de configuração se a API for alcançada; falha de rede é registrada como tal.

O download exige a confirmação do servidor e usa o conteúdo **editado**. Uma nova edição invalida a confirmação. Novo envio com erro remove o resultado anterior.

Para confrontar os avisos com as 12 faltas preanotadas, preencha `agente_apontou` e `conferencia_servidor` com `sim` ou `nao` na planilha e acrescente a evidência. Depois execute:

```bash
.venv/bin/python conferir.py resultados/IDENTIFICADOR/conferencia_minutas.csv
```

O script conta faltas confirmadas que o agente apontou ou deixou passar e mantém os itens não examinados como pendentes. Não representa aprovação humana automática. A interface também oferece a conferência das faltas das três minutas; esses registros ficam em `resultados/interface/` e podem ser baixados em Resultados. A sugestão registrada antes da conferência permanece identificada separadamente do texto ajustado no download.

## Desafio de portabilidade

`portabilidade.py` entrega as mesmas funções ao LangChain ou CrewAI e expõe as funções que gravam a auditoria dos dois resultados:

```python
from portabilidade import construir_langchain, gravar_langchain
from privacidade import proteger

agente = construir_langchain()
saida = agente.invoke({"messages": [{"role": "user", "content": proteger(pergunta)[0]}]})
gravar_langchain(saida, "resultados/fontes_langchain.json")
```

```python
from portabilidade import construir_crewai, gravar_crewai
from privacidade import proteger

resultado = construir_crewai(proteger(pergunta)[0]).kickoff()
gravar_crewai(resultado, "resultados/fontes_crewai.json")
```

Instale os frameworks alternativos separadamente (`langchain`, `langchain-openai` ou `crewai`) caso queira executar esse desafio. A leitura de fontes está testada com conversas de teste; os agentes alternativos não foram executados nesta entrega. No LangChain, os argumentos vêm de `AIMessage.tool_calls` e o retorno de `ToolMessage`, associados por ID. No CrewAI, ficam em `tasks_output[i].messages`.

## Estado da validação

**38 testes passaram; um foi pulado por falta de Agno.** A navegação, o percurso guiado, a persistência dos registros, a máscara, o bloqueio do modo OpenAI sem configuração, o tratamento de falhas e a preservação do texto editado entre seções foram exercitados com Streamlit AppTest. A demonstração das três revisões usa as sugestões preparadas. Os testes da fronteira com modelos usam dublês; não são evidência de respostas de IA nem de compatibilidade efetiva com o SDK.

A tentativa `--etapa todas` executou a parte offline e gravou a dependência pendente. Não há oito respostas novas, comparação medida de docstrings/paralelismo, revisão de IA das três minutas, custo mensal medido ou comprovação do guardrail em execução. A porta do servidor foi bloqueada por `PermissionError`; o percurso da interface foi validado por `AppTest`.

As perguntas, as minutas e o manual são fictícios. Para atender literalmente aos critérios da aula, substitua-os por dados reais anonimizados e pelo manual efetivo do setor, execute as etapas com rede e faça a conferência humana. Os números do professor em `../exemplos_referencia/resultado_frameworks.json` permanecem separados dos resultados desta implementação.
