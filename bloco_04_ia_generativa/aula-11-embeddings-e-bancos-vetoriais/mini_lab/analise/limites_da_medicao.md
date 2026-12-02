# Leitura dos resultados

Os dados completos estão em [avaliação local](../resultados/avaliacao_local.json).
O gabarito foi mantido após observar os erros, sem substituir perguntas para
melhorar o placar.

| Consulta | Esperado | Primeiro retornado | Posição correta | Leitura |
| --- | --- | --- | ---: | --- |
| Q01 | N01 | N01 | 1 | Distinguiu o teletrabalho integral do parcial |
| Q02 | N02 | N02 | 1 | Distinguiu o limite de duas jornadas |
| Q03 | N03 | N04 | 2 | Descanso remunerado ficou atrás de diárias |
| Q04 | N04 | N12 | 3 | Viagem oficial ficou atrás de transparência e recebimento de materiais |
| Q05 | N05 | N05 | 1 | Recuperou a autenticação com segundo fator |
| Q06 | N06 | N12 | 3 | Recuperação de arquivos ficou atrás de transparência e proteção de equipamentos |
| Q07 | N09 | N09 | 1 | Recuperou a estimativa anterior à compra |
| Q08 | N11 | N11 | 1 | Recuperou a prorrogação contratual |

O cálculo observado é `top1 = 5/8 = 0,625` e
`MRR = (1 + 1 + 1/2 + 1/3 + 1 + 1/3 + 1 + 1)/8 = 0,770833...`.
Todas as respostas esperadas aparecem no top-3 deste ensaio. Isso não altera o
resultado top-1 nem elimina os três erros na primeira posição.

Q09 foi excluída dessas contas. Seu ranking começou por N07 (0,887366), N06
(0,875004) e N08 (0,868796). A semelhança textual e numérica das resoluções
não produziu recuperação exata da referência. O filtro de igualdade sobre os
metadados retornou somente N08.

Há somente oito perguntas semânticas, um gabarito por pergunta e doze normas
fictícias. As perguntas são curtas e evitam todas as palavras do trecho esperado,
uma restrição didática que pode prejudicar o contexto. Os erros não isolam a
causa entre modelo, formulação e representação do acervo. Não foram medidos
documentos extensos, linguagem jurídica real, consultas sem resposta, concorrência
ou a qualidade de respostas geradas por LLM.

A execução foi feita em CPU, Python 3.14.4, ChromaDB 1.5.9 e
sentence-transformers 5.7.0. O JSON informa as demais versões e os tempos de
cada etapa. Não houve download dos pesos durante a medição. O experimento
tem uma execução por modelo disponível e não estabelece variância ou intervalos
de confiança.

Os sete testes automatizados passaram, incluindo cálculo com ausência do
gabarito, validação das paráfrases, isolamento de modelos, filtro com ano incorreto,
indexação sem duplicatas e reabertura do banco em outro processo. Eles verificam
o funcionamento do código; a qualidade semântica é evidenciada pela bateria real.

A OpenAI não foi medida: os campos correspondentes permanecem pendentes. Para
completar a comparação exigida pela apostila, configure a chave no `.env` e execute
`python src/comparador_embeddings.py --modelo openai` no ambiente virtual do lab.
