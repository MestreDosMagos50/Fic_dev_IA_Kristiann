# Mini LAB — Aula 04: Introdução ao CrewAI

A solução cobre os 15 itens das páginas 17–18 do PDF: dossiê próprio, rubrica prévia,
três agentes, quatro configurações em duas rodadas, juiz, propagação de erro,
delegação, guardrail e conclusão baseada nos registros.

## Executar

Use Python 3.13: o CrewAI 1.15.40 requer Python >=3.10 e <3.14.
O ambiente instalado nesta pasta já contém as dependências.

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_04/mini_lab
.venv/bin/python src/testes.py
.venv/bin/python src/executar.py
```

Para instalar em outra máquina com Python 3.13:

```bash
python3.13 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

A chave é lida do .env da aula 02, sem copiá-la. O .env local tem precedência.
MODELO_ANALISE e MODELO_JUIZ podem ser alterados; para outro modelo, cadastre
a tarifa em src/config.py. As quatro configurações usam o mesmo modelo de análise.
O juiz usa outro modelo para todas as notas. Novas execuções geram nova pasta.

```bash
.venv/bin/python src/executar.py --retomar resultados/IDENTIFICADOR
.venv/bin/python src/executar.py --desafio
```

A retomada exige os mesmos arquivos e modelos do manifesto e pula casos concluídos.
O desafio opcional adiciona um agente em três tarefas sequenciais. Falhas permanecem
registradas; não são substituídas por medições simuladas.

## Arquivos e requisitos

| Parte / itens | Implementação / evidência |
|---|---|
| 1 / 1–3 | dados/dossie_projeto.md, referencia.json e rubrica.json; hashes no manifesto |
| 2 / 4–6 | src/equipe.py: role, goal, backstory, context, output_pydantic e limites |
| 3 / 7–9 | src/executar.py: oito notas, juiz e métricas; medicoes.csv e relatorio.md |
| 4 / 10–12 | falha_sem_guardrail.json, falha_com_guardrail.json, eventos_guardrail.json, verificacao_falha.json e par delegacao |
| 5 / 13–15 | relatorio.md com conclusão de oito linhas, comparação com Seção 5.2 e revisão humana |
| Verificação | src/testes.py: adulteração, troca de campos, ausência de estrutura, dotação, narrativa e NaN |

O relatório está dentro da pasta indicada em resultados/ULTIMA_EXECUCAO.txt.
Cada execução inclui manifesto.json com versões, hashes e parâmetros.
requirements-lock.txt registra as versões efetivamente instaladas.

## Decisões do experimento

O caso público escolhido é do setor de compras e gestão documental de Itapuí/SP,
não uma alegação de vínculo do aluno com esse órgão. Usa o resumo oficial do processo,
sem presumir conteúdo dos anexos. Os fatos financeiros desconhecidos ficam nulos.
Os três aspectos são técnico, financeiro e documental; a tarefa final também analisa
datas e pendências documentais.

Backstory vazio implementa a configuração sem história, mantendo role e goal.
Entre as equipes com e sem história muda apenas backstory; entre a equipe com história
e a estruturada muda apenas output_pydantic. O expected_output fica igual, permitindo
comparação mais restrita que a do PDF. A ordem é invertida na segunda rodada.
Temperature=1 e reasoning_effort=none são mantidos em todas as configurações; há variação de geração. Duas rodadas não permitem separar
variabilidade de geração da variabilidade do juiz nem provar superioridade estatística.

O teste de falha troca R$ 60.375,00 por R$ 160.375,00 apenas no dossiê recebido pela
primeira tarefa, retira a economia pré-calculada e impede as seguintes de ver a fonte.
O guardrail usa referência confiável externa à cadeia e uma tentativa de correção.
O par de delegação mantém os mesmos agentes e tarefas; só muda allow_delegation.
A permissão não obriga os agentes a delegar.

## Custo e fontes

As requisições são auditadas no transporte HTTP síncrono da OpenAI, incluindo
eventuais conversões, delegações e respostas de erro; o consumo do CrewAI também é salvo.
Não são persistidos cabeçalhos nem a chave. Os custos do juiz ficam separados.
US$ é estimativa com tarifas do curso/aula 03; a página atual não lista os modelos
gpt-5.6-luna/terra. Não equivale a fatura nem inclui infraestrutura.

- [Caso público e dados do processo](https://www.itapui.sp.gov.br/portal/editais/0/4/1855/)
- [Agentes CrewAI](https://docs.crewai.com/en/concepts/agents)
- [Tarefas CrewAI](https://docs.crewai.com/en/concepts/tasks)
- [CrewAI no PyPI](https://pypi.org/project/crewai/1.15.40/)
- [Preços OpenAI](https://developers.openai.com/api/docs/pricing)

Consultados em 12/11/2026. O material usa CrewAI 1.15.21; foi instalado 1.15.40
e as versões exatas estão registradas para permitir reproduzir este trabalho.

## Resultados desta entrega

Consulte a [análise dos exemplos oficiais](analise/analise_exemplos.md), a
[conclusão com o desafio opcional](analise/conclusao.md) e o
[relatório completo](resultados/20261112T181055Z/relatorio.md).

## Interface visual e didática

Para explorar os resultados no navegador, execute:

```bash
.venv/bin/python interface/servidor.py
```

Abra **http://127.0.0.1:8764**. O painel tem gráficos, comparação de textos,
guia dos conceitos, teste do erro e botões para testes locais e novas execuções.
Veja o [guia do painel](interface/LEIA-ME.md). Abrir o painel não chama a OpenAI.
