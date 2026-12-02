# Minilab — Memória no atendimento de compras

O caso é fictício e segue o setor usado nas aulas anteriores. O roteiro acompanha uma correção de nota fiscal; o turno 5 informa um diagnóstico de saúde desnecessário. Cada uma das 8 verificações registra o turno de origem. O gabarito fica fora dos prompts.

## Explorar pela interface

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_07/mini_lab
bash abrir_interface.sh
```

Abre um protótipo no navegador e atualiza os resultados exibidos. Há explicações dos exemplos 01 a 04, comparação das estratégias, navegação pelas respostas de cada turno e reprodução das evidências de exclusão e vazamento. Funciona sem servidor e sem instalar pacotes. [Guia da interface](interface/README.md).

## Executar neste computador

O ambiente `.venv` já está preparado com dependências locais, sem modificar os ambientes das aulas anteriores.

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_07/mini_lab
.venv/bin/python executar.py --modo local
.venv/bin/python -m unittest testes -v
```

O modo local executa A, B e C no Agno real, com persistência SQLite e transporte HTTP simulado. Extrai as respostas por regras sobre o contexto recebido, sem consultar o gabarito. A inspeção de memórias usa dados de teste inseridos explicitamente. **Não há medição de tokens, extração por LLM ou custo neste modo.**

## Executar o experimento com OpenAI

```bash
.venv/bin/python executar.py --modo openai
```

Carrega `../../aula_02/mini_lab/.env`; variáveis exportadas e `.env` desta pasta têm precedência. Nenhuma chave é copiada para a aula 07. Há uma pré-verificação curta antes da rodada completa. A primeira tentativa neste ambiente falhou por `APIConnectionError`, antes de medir qualquer configuração. Uma execução posterior, `20261117T183040972677Z_openai`, foi concluída e está disponível na interface. O arquivo `ULTIMA_TENTATIVA_OPENAI.txt` registra a tentativa malsucedida; `ULTIMA_EXECUCAO.txt` aponta a última rodada concluída.

Esse comando executa cinco configurações sobre as mesmas 14 falas:

| Código | Estratégia |
| --- | --- |
| A | Sem memória e sem banco |
| B | Histórico completo, com teto experimental de 1000 execuções |
| C | Janela das últimas 3 execuções |
| D | Resumo e janela de 3 |
| E | Extração de memórias do usuário e janela de 3 |

O programa recria o objeto `Agent` a cada turno, mantendo a conversa no banco. Captura o `usage` de **todas as respostas HTTP** do cliente compartilhado pelo agente e pelos gerenciadores, incluindo chamadas de ferramenta e chamadas auxiliares. Testes com transporte simulado verificam esse caminho em D e E. As colunas de entrada T1/T7/T14 representam o consumo total do respectivo turno, incluindo auxiliares.

As tarifas padrão, **USD 0,20/1,20 por milhão**, são apenas a referência didática do material para `gpt-5.6-luna`. Não são cotação atual nem valor faturado. Altere `MODELO_AULA07` e as duas tarifas em `.env`, conforme `.env.example`, se necessário. Para outro modelo sem tarifas, o custo fica indisponível. Tokens de cache são registrados; o cálculo não aplica desconto de cache.

## Instalar em outro computador

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

O ambiente local atual reutiliza pacotes instalados por um arquivo `.pth` dentro de `.venv`. Essa configuração é específica deste computador; a instalação por `requirements.txt` é a forma portável. Agno foi fixado em 3.0.9 para corresponder ao material.

## Ler os resultados

Cada execução cria uma pasta própria em `resultados/`, sem apagar rodadas anteriores. O nome da última rodada concluída está em `ULTIMA_EXECUCAO.txt`.

| Arquivo | Conteúdo |
| --- | --- |
| `RELATORIO.md` | Tabela comparativa, necessidade e conclusão da rodada |
| `manifesto.json` | Modo, status, versões e origem das tarifas |
| `configuracao_*.json` | Respostas, verificações, consumo e duração |
| `ponto_virada.json` | Gerado online: estimativas marginal e acumulada |
| `inspecao_eliminacao.json` | Inventário por tabela, exclusões e pergunta após apagar |
| `vazamento.json` | Resposta recebida pelo segundo cidadão e regra corrigida |
| `expurgo.json` | Atendimento antigo removido das três tabelas e recente preservado |

O crescimento de entrada é ajustado por mínimos quadrados. A virada compara o custo crescente de B ao custo médio de D: registra tanto a próxima chamada quanto o custo acumulado. É extrapolação de 14 turnos, sob hipótese de custo constante do resumo; não comprova um cruzamento observado. A adoção de teto de 15 turnos para um serviço real é uma decisão separada do experimento B.

A classificação de necessidade é uma triagem por palavras, com revisão humana prevista. A exclusão usa uma transação sobre todas as tabelas, por `user_id` e vínculos de sessão; se sobrar um marcador em destino desconhecido, reverte a transação. Não depende de o modelo declarar que esqueceu. A pergunta posterior usa identificador opaco, nova sessão e extração desligada; a sessão criada pelo próprio teste também é eliminada.

Os bancos, ambientes e `.env` são ignorados pelo Git. Os relatórios preservam apenas evidências do caso fictício. A exclusão lógica do SQLite não cobre relatórios, cópias de segurança ou registros no provedor.

## Expurgo automático — desafio opcional

O modo local demonstra o expurgo sem pedir confirmação: insere dados de teste de um titular inativo há 31 dias nas tabelas `agno_sessions`, `agno_runs` e `agno_memories`, executa a rotina e verifica as três. Preserva o titular com atividade recente. A política didática é de **30 dias desde a última atividade do titular**; se houver uma conversa nova do mesmo titular, o conjunto permanece ativo.

Entrada própria para execução agendada:

```bash
.venv/bin/python expurgo.py /caminho/absoluto/atendimento.db --dias 30
```

Exemplo de linha diária no cron, para um banco dedicado de demonstração:

```cron
0 3 * * * cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_07/mini_lab && .venv/bin/python expurgo.py /caminho/absoluto/atendimento.db --dias 30
```

O prazo de 30 dias é uma escolha do exercício. A conservação de documentos oficiais exige política própria e análise das hipóteses legais; a LGPD prevê limites de necessidade e hipóteses de conservação. [LGPD, texto atualizado na Câmara dos Deputados](https://www2.camara.leg.br/legin/fed/lei/2018/lei-13709-14-agosto-2018-787077-normaatualizada-pl.html).

A distinção entre memória por pessoa e histórico por conversa segue a [documentação oficial do Agno](https://docs.agno.com/tutorials/product-agents/sessions-and-memory), conferida também contra o código da versão instalada.
