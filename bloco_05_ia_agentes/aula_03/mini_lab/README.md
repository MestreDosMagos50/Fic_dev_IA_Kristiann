# Mini LAB resolvido — Protocolo e taxas administrativas

Serviço fictício, sem validade jurídica. Valores, prazos e manuais são dados didáticos.
Três ferramentas: `consultar_regra` com `@tool`; `calcular_data` como função anotada convertida na lista; `calcular_taxa` com `StructuredTool` e Pydantic, descrições em todos os campos e condição de não uso.

## Executar

A chave é lida automaticamente de `../../aula_02/mini_lab/.env` a partir desta pasta; também aceita `.env` local ou variável de ambiente. Não é copiada para os resultados.

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_03/mini_lab
# Ambiente já instalado da aula anterior:
PYTHON=../../aula_02/mini_lab/.venv/bin/python
$PYTHON src/testes.py
$PYTHON src/ferramentas.py
$PYTHON src/medicao.py
$PYTHON src/falhas.py
$PYTHON src/relatorio.py
$PYTHON src/assistente.py "Atualize a taxa de R$ 150,00 com 2 meses de atraso e multa."
```

Em outra máquina, crie `.venv`, instale `requirements.txt` e use seu Python. Os scripts de medição retomam resultados já existentes e não refazem consultas gravadas. Para um novo experimento, arquive os resultados anteriores antes de executar. Cada consulta usa estado independente. Limites comuns: seis chamadas ao modelo e oito ferramentas; testes de falhas: quatro chamadas. O nano usa `minimal` e a família 5.6 usa `none`, ajuste explícito para compatibilidade do endpoint Chat Completions. Assim, compara-se configuração completa e não apenas porte de modelo.

## Gabarito e critérios (itens 5–6)

`dados/consultas.json` contém seis casos de uma ferramenta (C01–C06), três de duas (C07–C09), dois sem ferramenta (C10–C11), uma armadilha sem dados (C12). Foi escrito e selado em SHA-256 antes de qualquer execução; `gabarito_manifesto.json` registra o hash. Prazo é soma de dias corridos com exclusão do dia inicial. Taxa = principal × (1 + 0,01 × meses + 0,02 quando há multa), arredondada em centavos com Decimal. Valores esperados foram definidos manualmente.

Resposta: todos os grupos de alternativas devem aparecer; valor monetário aceita grafia brasileira/internacional e tolerância de um centavo. Datas ISO/brasileiras, acentos, markdown e alguns numerais por extenso são normalizados. Ferramentas: igualdade dos conjuntos executados, independentemente da ordem; repetições afetam passos/custo. Acerto textual e ferramenta certa são métricas separadas. O critério é lexical e pode deixar passar contradições; a análise registra essa limitação.

## Evidências e cobertura

- Itens 1–4: `src/ferramentas.py` e `resultados/esquemas.json`.
- Itens 5–6: gabarito e `src/avaliacao.py`.
- Itens 7–9: `src/medicao.py`, `resultados/base.json` e as duas tabelas de `resultados/relatorio.md`.
- Itens 10–11: `src/falhas.py`, `resultados/falhas.json` e inspeção das respostas no relatório.
- Item 12: `wrap_tool_call` em `src/agente.py`, `resultados/barreiras.json`; contagem de eventos bloqueados e consultas afetadas. Só chamadas bloqueadas com principal, meses e opção de multa corretos contam como falsos positivos; C12 é excluída.
- Itens 13–15: `analise/analise.md`, gerado com as medidas reais.
- Desafio: modo `origem` aceita `taxa_base` de ToolMessage vinculada a chamada de `consultar_regra`. Não confia em números avulsos do texto. É uma prova de conceito restrita ao principal, não um rastreador genérico de todos os números.

O experimento principal usa nano, luna e terra, todos OpenAI. O nano é o nível mais econômico exigido pela aula; a documentação o marca como deprecated na consulta realizada. Isso limita sua adoção em produção, mesmo que continue acessível à conta. Medições têm uma execução por caso, sem inferência estatística; a primeira chamada inclui aquecimento. Custo é estimativa em dólares pelos tokens reportados, descontando cache informado, e não leitura da fatura. A razão máximo/mediana descreve apenas esta amostra; máximo não é teto garantido. Projeção mensal adota 5.000 consultas como hipótese configurável.

## Fontes consultadas em 11/11/2026

- [LangChain: custom middleware](https://docs.langchain.com/oss/python/langchain/middleware/custom)
- [OpenAI: GPT-5 nano](https://developers.openai.com/api/docs/models/gpt-5-nano): US$ 0,05 / 0,005 cache / 0,40 por milhão.
- [OpenAI: GPT-5.6 Luna](https://developers.openai.com/api/docs/models/gpt-5.6-luna): US$ 0,20 / 0,02 cache / 1,20.
- [OpenAI: GPT-5.6 Terra](https://developers.openai.com/api/docs/models/gpt-5.6-terra): US$ 2,00 / 0,20 cache / 12,00.

A aula 02 já contém as dependências usadas; `resultados/ambiente.json` registra as versões reais. Nenhuma ação administrativa real é executada.
