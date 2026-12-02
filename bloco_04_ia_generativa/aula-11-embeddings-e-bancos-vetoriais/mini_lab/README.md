# Mini LAB — Busca semântica de um acervo normativo

Resolução das três partes do Mini LAB da Aula 11 (páginas 16–17 da apostila).
O repositório escolhido é **ChromaDB 1.5.9**, persistido em disco, com distância
de cosseno e geração explícita dos embeddings.

**Resultado registrado:** E5 local com 5/8 acertos top-1 (62,5%), MRR 0,7708 e
0,3662 s no total semântico; sete testes passaram. A medição OpenAI está
pendente de uma chave válida. Os [relatórios](resultados/quadro_comparativo.md)
e a [análise](analise/recomendacao_arquitetura.md) distinguem os resultados
medidos das etapas ainda pendentes.

## Acervo e gabarito

Os dados representam normas internas de um órgão **fictício**, criadas para este
exercício. Números, regras e limites não representam legislação vigente nem
normas reais de qualquer órgão. Essa escolha permite publicar e enviar o acervo
didático à API sem incluir processos ou informações pessoais.

[`dados/acervo.json`](dados/acervo.json) contém exatamente 12 parágrafos,
identificados por `id`, `tipo`, `numero`, `ano` e `assunto`. Os assuntos são
pessoal, tecnologia, compras e transparência. N01 e N02 formam o caso difícil:
teletrabalho integral por até cinco dias e parcial por até dois dias, com a
mesma redação restante. N08 é a norma citada pelo número na nona consulta.

[`dados/consultas.json`](dados/consultas.json) contém o gabarito elaborado antes
da execução. A validação exige que as oito perguntas semânticas não compartilhem
nenhuma palavra com o respectivo parágrafo esperado, inclusive após normalizar
acentos e maiúsculas. Não há remoção de artigos ou preposições nessa checagem.

| Consulta | Trecho esperado | Intenção |
| --- | --- | --- |
| Q01 | N01 | Atuar remotamente pela semana inteira |
| Q02 | N02 | Trabalhar remotamente duas jornadas |
| Q03 | N03 | Dividir o descanso remunerado |
| Q04 | N04 | Receber ajuda financeira em viagem oficial |
| Q05 | N05 | Confirmar identidade novamente no login |
| Q06 | N06 | Recuperar arquivos perdidos |
| Q07 | N09 | Estimar antecipadamente o custo de suprimentos |
| Q08 | N11 | Prolongar fornecimento vigente |
| Q09 | N08 | Localizar a Resolução 204/2026 |

O programa grava `gabarito_previo.json` antes de chamar os modelos. Cada avaliação
registra o SHA256 do acervo e das consultas. Se esses dados mudarem, resultados
antigos deixam de entrar no quadro comparativo. O gabarito não é ajustado conforme
o ranking obtido.

## Preparação e execução

Python 3.10 ou superior. Execute a partir desta pasta:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Para máquinas sem GPU, é possível instalar primeiro o PyTorch para CPU:

```bash
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
```

Preencha `OPENAI_API_KEY` no `.env` para medir a OpenAI. O programa também aceita
a variável exportada no ambiente e `--env-file /caminho/arquivo.env`; não procura
credenciais nas pastas das outras aulas.

```bash
# Validação sem rede, chave ou pacotes externos:
python src/comparador_embeddings.py --validar

# Comparação solicitada na apostila:
python src/comparador_embeddings.py --modelo ambos

# Somente o modelo local (primeira execução pode baixar os pesos):
python src/comparador_embeddings.py --modelo local

# Se os pesos já estiverem em cache, exige operação local sem download:
HF_HUB_OFFLINE=1 python src/comparador_embeddings.py --modelo local --offline

# Após configurar a chave, completa a linha da OpenAI preservando a medição local:
python src/comparador_embeddings.py --modelo openai

# Testes sem chamadas de API nem download de pesos:
python -m unittest discover -s src -p 'test_*.py' -v
```

Os caminhos padrão partem do arquivo Python: os comandos também funcionam
quando chamados por caminho absoluto de outro diretório. `--banco` e
`--resultados` permitem usar pastas diferentes. O E5 roda em CPU, com no máximo
quatro threads do PyTorch, vetores normalizados e os prefixos do Model Card.
Trechos acima do limite do modelo local são recusados, evitando truncamento
silencioso.

Sem chave válida, a linha OpenAI fica **pendente**, sem números estimados. Em
`--modelo ambos`, a execução local continua e o comando termina com código 1
se algum modelo não foi medido. Uma falha de API não troca o modelo por outro.
Uma execução solicitada e concluída retorna código 0.

## Medição e artefatos

Os 12 trechos são indexados em coleções separadas por modelo, dimensões e
conteúdo. `upsert` permite repetir o experimento sem duplicar registros; os
embeddings são gerados novamente em cada medição. As oito consultas são
executadas uma a uma e cada ranking contém os 12 documentos.

- **Top-1:** quantidade de gabaritos na primeira posição dividida por 8.
- **MRR:** média de `1 / posição` do trecho esperado; ausência contribui com zero.
- **Tempo total:** geração dos embeddings do acervo, `upsert` e as oito consultas
  com geração de vetor e busca. A preparação é registrada à parte.
- **Q09:** excluída das métricas acima. Há ranking vetorial e `get(where=...)`
  com `$and` sobre tipo, número e ano. O filtro é explícito, definido no gabarito;
  não há extração automática de referências em perguntas arbitrárias.

| Artefato | Conteúdo |
| --- | --- |
| `resultados/gabarito_previo.json` | Gabarito e hash dos dados antes das chamadas |
| `resultados/avaliacao_local.json` | Métricas, rankings, tempos e versões do E5 |
| `resultados/avaliacao_openai.json` | Avaliação OpenAI ou motivo da pendência |
| `resultados/resumo.json` | Consolidação das duas condições |
| [Quadro comparativo](resultados/quadro_comparativo.md) | Métricas e posições por consulta |
| [Consulta por número](resultados/consulta_por_numero.md) | Ranking, escores e filtro de Q09 |
| [Recomendação](analise/recomendacao_arquitetura.md) | Decisão técnica e limites da evidência |

O custo monetário não é estimado com tabela de preços fixa: a API registra os
tokens efetivamente usados. A execução local usa recursos da máquina; ausência
de cobrança de API não significa custo de infraestrutura igual a zero.

Os testes usam vetores controlados apenas para conferir persistência, cosseno,
filtro e isolamento das coleções. Esses vetores não são usados nos resultados
dos modelos. Sem Chroma instalado, o teste de integração é marcado como ignorado.

## Critérios da apostila

| Critério | Implementação |
| --- | --- |
| Doze trechos, metadados e casos difíceis | `dados/acervo.json` e validação em `src/dados.py` |
| Indexação e busca no repositório escolhido | `src/banco_vetorial.py` com Chroma persistente |
| Oito consultas e gabarito prévio | `dados/consultas.json` e `gabarito_previo.json` |
| Top-1 e MRR para cada modelo | `src/metricas.py`; medição OpenAI depende de chave válida |
| Nona consulta por número | Ranking separado e filtro estruturado em Q09 |
| Comparação e recomendação | Quadros gerados e parecer em `analise/` |
