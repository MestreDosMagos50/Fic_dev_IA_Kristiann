# Mini LAB — Orquestração de Equipes no CrewAI

O setor adotado é compras e gestão documental. As três áreas são atendimento
documental, conformidade e tecnologia. Os seis casos foram criados para o
exercício e os rótulos esperados foram registrados antes da execução. Consulte
[a proveniência](dados/proveniencia.json).

**Estado da entrega:** 31 verificações passaram: oito do Flow, sete do painel
Python e 16 do JavaScript, incluindo o novo percurso guiado. Os três ramos foram
executados no modo didático com estado lido do SQLite. A tentativa real da API
falhou na resolução de DNS; não há comparação medida dos gerentes. Veja a
[análise do PDF](analise/analise_aula05.md) e a
[demonstração offline](resultados/demonstracao_offline/LEIA-ME.md).

## Interface e exemplos originais

Abra a [interface guiada](interface/index.html) e clique em **Começar o exemplo guiado**.
O exemplo recomendado já vem preenchido. A interface explica cada etapa antes
de pedir que você confira a resposta. Os códigos e as comparações ficam na área
opcional **Entender a aula**. Ao abrir o HTML diretamente, os pedidos ficam
guardados apenas no navegador.

Para executar o Flow real e gravar os pareceres em SQLite, rode:

```bash
bash abrir_painel.sh
```

Abra **http://127.0.0.1:8765**. No modo didático, a minuta é escrita por código
e os botões informam o desfecho do parecer ao Flow; nenhuma chamada de modelo
é feita. O modo OpenAI executa a equipe e interpreta os pareceres com o modelo.
A chave continua sendo lida da aula 02, sem cópia. Um pedido restritivo inicial
está pendente para você experimentar.

Veja o [guia da interface](interface/LEIA-ME.md) e a
[análise dos oito arquivos do ZIP](analise/analise_exemplos_zip.md).

## Desafio: trocar o classificador por uma regra

```bash
../../aula_04/mini_lab/.venv/bin/python src/desafio.py
../../aula_04/mini_lab/.venv/bin/python src/desafio.py --com-modelo
```

A primeira opção mede somente a regra e já obteve **3/3 acertos e zero chamadas**
nos casos M2, M3 e M4; consulte [o registro](resultados/desafio/regra.json).
A segunda compara com o modelo e requer rede. Uma chamada economizada por
pedido continua sendo uma estimativa até que essa comparação seja concluída.
A comparação está em **Entender a aula → Quero comparar com uma IA de verdade**.

## Executar neste computador

A solução reutiliza as dependências já instaladas no ambiente da aula 04 e lê
a chave do `.env` da **aula 02**, sem copiá-la. Um `.env` nesta pasta tem
precedência sobre o da aula 02; variáveis já exportadas têm prioridade.

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_05/mini_lab
../../aula_04/mini_lab/.venv/bin/python src/testes.py
../../aula_04/mini_lab/.venv/bin/python src/executar.py --simular-revisao
```

Os testes são offline. O experimento faz chamadas reais à OpenAI e salva consumo,
delegações e respostas. `--simular-revisao` injeta dois pareceres fictícios pelo
provider nativo do `human_feedback`: um ajuste e uma aprovação. O modelo ainda
interpreta esses pareceres, por isso essa etapa também pode consumir chamadas.
O resultado fica marcado como `aprovada_em_simulacao`.

Para ver os três ramos sem conexão, execute a demonstração. Ela usa dublês
determinísticos na geração da equipe e na interpretação dos pareceres;
não representa execução de modelos nem mede delegações hierárquicas:

```bash
../../aula_04/mini_lab/.venv/bin/python src/demonstracao_offline.py
```

Sem a opção, o fluxo restritivo **pausa em SQLite**, aguardando a pessoa revisar.
Os outros casos continuam. Nenhum modo envia mensagens nem modifica documentos.

```bash
../../aula_04/mini_lab/.venv/bin/python src/executar.py --etapa fluxos
```

Para instalar em ambiente independente, use Python >=3.10 e <3.14, preferencialmente
3.13, e as versões de `requirements.txt`:

```bash
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python src/testes.py
.venv/bin/python src/executar.py --simular-revisao
```

`MODELO_AULA05` permite substituir o modelo de referência do curso, desde que ele
aceite os parâmetros de `src/config.py`. A entrega não estima preços nem usa
tarifas de modelos diferentes.

## Resultados e retomada do experimento

Cada execução cria uma pasta em `resultados/`. `ULTIMA_EXECUCAO.txt` aponta para a
última execução concluída. O relatório inclui as tabelas e a análise de oito
linhas solicitada. `medicoes.csv` permite conferir os Flows em uma planilha.
`ULTIMA_TENTATIVA.txt` aponta também para uma tentativa interrompida. O arquivo
`requirements-lock.txt` registra as versões do ambiente usado na validação.

```bash
../../aula_04/mini_lab/.venv/bin/python src/executar.py \
  --retomar resultados/IDENTIFICADOR --simular-revisao
```

A retomada pula configurações já concluídas e exige os mesmos dados, modelo e
modo de revisão. Ela não equivale à retomada de um parecer humano: esta usa
`from_pending` e `resume`, descritos abaixo. Falhas ficam registradas sem receber
contagens fictícias. Uma configuração hierárquica interrompida é executada de
novo por inteiro; as chamadas anteriores continuam registradas na falha.

## Conferir e responder a um parecer pendente

Nos arquivos `flow_completo_*_M4.json`, o campo `estado.id` identifica o fluxo.
Primeiro consulte a minuta, sem chamar modelos:

```bash
../../aula_04/mini_lab/.venv/bin/python src/revisar.py \
  --banco resultados/IDENTIFICADOR/flow_states.db --id UUID_DO_FLUXO
```

Depois de ler a minuta, forneça seu próprio parecer:

```bash
../../aula_04/mini_lab/.venv/bin/python src/revisar.py \
  --banco resultados/IDENTIFICADOR/flow_states.db --id UUID_DO_FLUXO \
  --parecer 'Peço ajuste: explique a natureza temporária da restrição.'
```

O fluxo redige outra minuta e pausa de novo. Uma aprovação explícita confirma a
versão revisada localmente. Enter/parecer vazio significa `ajustar`. O histórico
completo é copiado para o estado Pydantic e confirmado com `load_state`.
Os registros de retomada ficam em `parecer_UUID_N.json`; os arquivos da rodada
inicial permanecem como evidência daquele momento. A identificação é local,
sem autenticação de revisor ou assinatura eletrônica.

## Relação com os 15 itens do PDF

| Itens | Implementação e evidência |
|---|---|
| 1–2 | `dados/manifestacoes.json`, `proveniencia.json` e `src/equipe.py`: seis casos e três especialistas com limites de atuação |
| 3–5 | `hierarquia_automatico.json`, `hierarquia_definido.json` e relatório: eventos de delegação, especialistas distintos e chamadas reais |
| 6–8 | `Pedido`, `TriagemBasica`, `diagramas/basico/` e rascunho anterior à execução |
| 9–10 | `TriagemCompleta`: equipe sequencial no ramo restritivo, inputs, token_usage, duas partidas e and_ |
| 11–12 | human_feedback com emit/default conservador, @persist, pareceres no estado e leitura do SQLite |
| 13–15 | `relatorio.md`, seção “Análise solicitada — oito linhas” |
| Desafio | `src/desafio.py`, medição em `resultados/desafio/regra.json` e comparação `completo_modelo` × `completo_regra` quando houver rede |

**Limites de cumprimento:** o item 1 pede manifestações reais anonimizadas;
os casos desta entrega são fictícios e devem ser substituídos para atender
literalmente a esse requisito. A simulação valida a integração da aprovação;
o parecer real deve ser dado por uma pessoa no modo pendente ou terminal.

## Diagrama e decisões técnicas

O [rascunho prévio](analise/desenho_previo.mmd) descreve o percurso esperado.
`plot(show=False)` gera o HTML interativo **antes de qualquer kickoff**;
a pasta inteira, incluindo CSS/JS, é preservada em `diagramas/`. Os roteadores
têm retorno `Literal` para que o desenho inclua os três rótulos dinâmicos.
O laço de ajuste passa por uma etapa explícita porque o gerador instalado omite
arestas de um roteador que retornam diretamente a ele. Os diagramas finais
estão também em [diagramas/](diagramas/). Para gerá-los sem executar modelos:

```bash
../../aula_04/mini_lab/.venv/bin/python src/gerar_diagramas.py
```

A junção `and_` impede classificar antes de registrar e conferir. O `or_` final
arquiva uma única vez. A restrição formal tem precedência sobre dados pessoais;
metadados insuficientes seguem para revisão, nunca para divulgação presumida.
Essas regras são didáticas e dependem de metadados conferidos por uma pessoa.
Não implementam uma decisão jurídica automática nem fazem a tarja de PDFs.

O estado SQLite é isolado por execução e por UUID. `token_usage` da equipe é
preservado em cada revisão. O transporte HTTP registra requisições reais à API,
sem cabeçalhos ou credenciais; o relatório distingue essa contagem da métrica
`successful_requests` do CrewAI. O executor final registrado costuma ser o
gerente: quem recebeu a delegação é identificado pelos eventos da ferramenta.

CrewAI 1.15.40 é a versão instalada, enquanto o material cita 1.15.21. Nesta
versão o Flow inicializa memória vetorial automaticamente; o projeto usa o
atributo interno `_skip_auto_memory`, também utilizado pelos Flows internos,
pois só precisa do estado Pydantic. Essa adaptação fica vinculada à versão fixada.

O ambiente de execução restrito bloqueia `send()` em socketpair local, impedindo
o asyncio de despertar ao receber resultados de threads. `src/compat.py` detecta
esse bloqueio e acrescenta um timer de 50 ms aos loops. Num terminal com essa
permissão, a política padrão permanece intacta. Isso não habilita rede nem muda
o roteamento dos agentes.

## Referências

- PDF local da aula 05, especialmente páginas 4–13 e 15–17.
- [CrewAI: Flows](https://docs.crewai.com/en/concepts/flows).
- [CrewAI: gerente personalizado](https://docs.crewai.com/en/learn/custom-manager-agent).
- [CrewAI: feedback humano e retomada](https://docs.crewai.com/en/learn/human-feedback-in-flows).

Documentação consultada em 13/11/2026; os detalhes foram conferidos no código
da versão instalada. Os exemplos completos foram recebidos no ZIP fornecido
pelo usuário, preservados e analisados em `analise/analise_exemplos_zip.md`.
