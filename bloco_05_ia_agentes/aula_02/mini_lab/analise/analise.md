# Parte 4 — Análise

> Os campos marcados com **⟨preencher⟩** dependem da execução de `src/parte3_medicao.py`
> com uma `OPENAI_API_KEY` válida. Copie os números de `resultados/tabela_medicao.md`;
> não use os da aula.

## Tabela (item 8)

| Implementação | Campos corretos | Entrada | Saída | Latência | US$ (10 docs) |
|---|---|---|---|---|---|
| SDK openai puro | 60/60 | 6.128 | 788 | 1,78 s | 0,00217 |
| LangChain + JsonOutputParser | 60/60 | 3.068 | 847 | 1,56 s | 0,00163 |
| LangChain + with_structured_output | 60/60 | 6.128 | 813 | 1,56 s | 0,00220 |

**Troca de provedor (item 9):** destino OpenAI (`gpt-4.1-mini`), 60/60 campos corretos, 6.138 entrada, 464 saída, latência média 1,08 s — **1 linha alterada** (a construção do modelo `init_chat_model` em `parte3_troca_provedor.py`); template, cadeia e esquema Pydantic foram importados sem mudança.

## 10. A exatidão decide, ou outra coluna?

⟨Ajuste após medir.⟩ A hipótese, apoiada na aula, é que a exatidão vem do **esquema** e
não do framework: SDK puro e `with_structured_output` declaram o mesmo `Documento` e devem
empatar. O parser de texto pode ficar alguns campos atrás. Com 60 campos, uma diferença de
1 ou 2 acertos não justifica a escolha. A decisão vai para outras colunas.

No setor de protocolo, a coluna que mais pesa é a **manutenção/portabilidade**. O órgão
mantém vários scripts que chamam modelos. A desativação de um modelo (o caso da SEFAZ na
abertura da aula) custa semanas sem uma camada comum, e com LangChain custa uma linha.
O custo por chamada fica em segundo plano porque o volume é moderado (ver item 11).
**Escolha: LangChain + `with_structured_output`.** Ele tem a exatidão do esquema declarado
e a troca de fornecedor em uma linha. O preço é usar a guarda de parâmetros do desafio.

## 11. Custo mensal estimado

Volume do setor: **5.000 documentos/mês** (ajustável via `VOLUME_MENSAL`).
Fórmula: `custo_10_docs / 10 × 5.000`. A coluna `US$/mês` da tabela gerada já traz o cálculo.

| Implementação | US$/mês |
|---|---|
| SDK openai puro | US$ 1,09 |
| LangChain + JsonOutputParser | US$ 0,82 |
| LangChain + with_structured_output | US$ 1,10 |

Ordem de grandeza com os números da aula (US$ 0,0036–0,0042 por 20 docs): de **US$ 0,90 a
US$ 1,06 por mês**. O acréscimo de cerca de 30% de entrada do `with_structured_output` dá
aproximadamente **US$ 0,12/mês**. Nessa escala ele **não altera a decisão**. Ele só passaria
a pesar com volume várias ordens de grandeza maior, quando o custo por chamada domina o
orçamento.

## 12. Modo de falha de maior risco

**Parâmetro descartado em silêncio (Seção 7.1).** No protocolo, a extração alimenta o
cadastro do processo e o controle de **prazos** (`prazo_dias`). Suponha que alguém configure
`temperature=0` para ter respostas reprodutíveis em auditoria, ou um limite de saída. O
LangChain pode aceitar a configuração e não aplicá-la. O código roda, os testes passam e
ninguém recebe erro. O sistema perde a premissa sobre a qual foi auditado, e uma variação
no prazo extraído leva a perda de prazo processual ou administrativo. Os outros modos são
mais visíveis:

- importação 0.x: o erro aparece na hora;
- tokens extras: custo pequeno e mensurável;
- variação de chaves: o esquema declarado elimina.

Evidência local em [`saida_offline_modos_falha.txt`](../resultados/saida_offline_modos_falha.txt):
`temperature=0.3` pedido, payload enviado `{'model': 'gpt-5.6-luna', 'stream': False, 'max_completion_tokens': 500}`.

## Desafio opcional

Com `temperature=0.2`, o resultado foi `m.temperature = None` e
`_default_params = {'model': 'gpt-5.6-luna', 'stream': False}`. **O parâmetro não chegou ao modelo.**

Garantia em produção:

1. **Construção conferida.** Todo modelo nasce por `modelo_conferido()`
   ([desafio_temperature.py](../src/desafio_temperature.py)). A função compara cada
   parâmetro pedido com `_get_request_payload()` e lança `ConfiguracaoDescartada` se algo
   sumiu. Traduções legítimas (`max_tokens → max_completion_tokens`) ficam numa lista explícita.
2. **Teste automatizado no CI** que chama essa função para cada configuração usada pelo órgão.
   Assim a atualização do LangChain ou a troca de modelo quebra o build, e não a produção.
3. **Configuração centralizada** (`config.py`), sem parâmetros espalhados pelos scripts.
4. **Log do payload efetivo** (sem dados pessoais) na primeira chamada de cada processo,
   para auditoria.
