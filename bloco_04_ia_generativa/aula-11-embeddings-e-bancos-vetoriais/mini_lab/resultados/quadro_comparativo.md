# Comparação de embeddings — Aula 11

Medições das oito consultas semânticas; Q09 é analisada separadamente.

| Modelo | Situação | Top-1 | MRR | Tempo total (s) | Preparação (s) |
| --- | --- | ---: | ---: | ---: | ---: |
| text-embedding-3-small | Medido | 8/8 (100.0%) | 1.0000 | 9.3538 | 0.9488 |
| intfloat/multilingual-e5-small | Medido | 5/8 (62.5%) | 0.7708 | 0.2473 | 4.4347 |

Tempo total = embeddings dos 12 documentos + indexação + oito consultas sequenciais
(embedding e busca). Preparação inclui imports, carga do modelo e abertura do banco;
fica fora do total, mas é informada separadamente. Q09 também fica fora do total.
O relatório JSON detalha cada etapa, versões e ambiente. Tempos dependem de cache,
CPU, rede e estado prévio do banco. Esta é uma execução por modelo, sem inferência estatística.
Acerto top-1 = acertos / 8. MRR = soma de 1/posição / 8; ausência vale zero.
O ranking contém os 12 documentos: não se trata de MRR@3.

## text-embedding-3-small

| Consulta | Correto | Primeiro retornado | Posição correta | Tempo (s) |
| --- | --- | --- | ---: | ---: |
| Q01 | N01 | N01 | 1 | 0.8475 |
| Q02 | N02 | N02 | 1 | 0.5065 |
| Q03 | N03 | N03 | 1 | 1.0249 |
| Q04 | N04 | N04 | 1 | 1.0227 |
| Q05 | N05 | N05 | 1 | 0.9237 |
| Q06 | N06 | N06 | 1 | 0.4722 |
| Q07 | N09 | N09 | 1 | 0.5426 |
| Q08 | N11 | N11 | 1 | 0.6238 |

## intfloat/multilingual-e5-small

| Consulta | Correto | Primeiro retornado | Posição correta | Tempo (s) |
| --- | --- | --- | ---: | ---: |
| Q01 | N01 | N01 | 1 | 0.0127 |
| Q02 | N02 | N02 | 1 | 0.0146 |
| Q03 | N03 | N04 | 2 | 0.0121 |
| Q04 | N04 | N12 | 3 | 0.0125 |
| Q05 | N05 | N05 | 1 | 0.0121 |
| Q06 | N06 | N12 | 3 | 0.0122 |
| Q07 | N09 | N09 | 1 | 0.0132 |
| Q08 | N11 | N11 | 1 | 0.0105 |
