# Mini LAB — Aula 02: Introdução ao LangChain

> **Pergunta do lab:** o LangChain compensa no contexto do meu órgão?
> A resposta vem de medição própria: a mesma extração implementada três vezes
> (SDK puro × LangChain + parser × LangChain + esquema), sobre o mesmo conjunto e o mesmo modelo.

## Estrutura

```
mini_lab/
├── .env.example               # modelo de credenciais (copie para .env)
├── requirements.txt
├── dados/
│   └── documentos_setor.jsonl # 10 documentos + gabarito escrito à mão (Parte 2)
├── src/
│   ├── config.py              # modelo de referência, preços, volume mensal
│   ├── esquema.py             # classe Pydantic Documento + instrução única
│   ├── conferencia.py         # regras de conferência campo a campo
│   ├── parte1_destinos.py     # ≈ exemplo01: mesma pergunta, 3 destinos, com aquecimento
│   ├── parte1_modos_falha.py  # ≈ exemplo05: 4 modos de falha da Seção 7
│   ├── parte3_medicao.py      # ≈ exemplo04: as 3 implementações + tabela
│   ├── parte3_troca_provedor.py # item 9: troca de provedor alterando 1 linha
│   └── desafio_temperature.py # desafio opcional + guarda de produção
├── resultados/                # saídas geradas pelos scripts
└── analise/
    └── analise.md             # Parte 4 — respostas
```

## Parte 1 — Preparação

```bash
cd bloco_05_ia_agentes/aula-02-introducao-langchain/mini_lab
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # preencha OPENAI_API_KEY (GROQ/HF são opcionais)

python src/parte1_destinos.py     # item 2: tempos por destino (aquecimento já descartado)
python src/parte1_modos_falha.py  # item 3: confira o bloco 2 (temperature descartado)
```

Versões instaladas neste ambiente: `langchain 1.4.10`, `langchain-core 1.7.7`,
`langchain-openai 1.7.4`, `langchain-groq 1.1.3`, `langgraph 1.2.20`, `openai 3.49.0`.

## Parte 2 — Conjunto de avaliação

[`dados/documentos_setor.jsonl`](dados/documentos_setor.jsonl): 10 documentos de protocolo
(ofícios, memorandos, despachos, portaria, nota de empenho, requerimento) × **6 campos** = 60 campos.

| Campo | Tipo | Regra de conferência |
|---|---|---|
| `tipo` | Literal (6 espécies) | igualdade exata |
| `numero` | str | normalizado (`045/2026-GAB` = `45/2026`) |
| `data` | `AAAA-MM-DD` | igualdade exata |
| `valor` | float \| null | tolerância de R$ 0,01; `null` só bate com `null` |
| `interessado` | str | contido ou similaridade ≥ 60% |
| `prazo_dias` | int \| null | igualdade |

Casos difíceis incluídos (item 6):

| Caso | Documentos |
|---|---|
| Campo inexistente (`valor` = null) | doc03, doc06, doc10 |
| Valor por extenso | doc05 (“três mil e quinhentos reais”), doc08 (“dois mil, novecentos… e oitenta centavos”) |
| Prazo por extenso | doc07 (“dez dias”), doc10 (“vinte dias”) |
| Data por extenso | doc10 (“primeiro de setembro de dois mil e vinte e seis”) |
| Número com sigla/fora do cabeçalho | doc01, doc05 (número no rodapé) |

O gabarito foi escrito antes de qualquer execução; `conferencia.py` confere o gabarito contra
si mesmo com 60/60.

## Parte 3 — Medição

```bash
python src/parte3_medicao.py                      # gera resultados/tabela_medicao.md e medicao.json
python src/parte3_troca_provedor.py               # outro modelo OpenAI (padrão gpt-4.1-mini)
DESTINO_ALT=groq python src/parte3_troca_provedor.py   # ou hf, se houver chave
```

- Mesmo modelo (`MODELO_REFERENCIA`, padrão `gpt-5.6-luna`) e mesma instrução nos três caminhos.
- Chamada de aquecimento descartada antes de medir a latência.
- Tokens do LangChain lidos com `get_usage_metadata_callback`; custo calculado a partir do consumo.
- Preço do `gpt-5.6-luna` derivado da tabela da própria aula: US$ 0,20/1M entrada, US$ 1,20/1M saída.
- Projeção mensal usa `VOLUME_MENSAL` (padrão 5.000 docs/mês).

## Parte 4 — Análise

Ver [`analise/analise.md`](analise/analise.md).

## Desafio opcional

```bash
python src/desafio_temperature.py
```

Mostra `_default_params` sem `temperature` e aplica `modelo_conferido()`, que lança
`ConfiguracaoDescartada` quando um parâmetro pedido não aparece no payload enviado.
