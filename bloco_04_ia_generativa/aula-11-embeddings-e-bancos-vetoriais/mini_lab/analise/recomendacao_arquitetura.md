# Recomendação — modelo e repositório

Parecer sobre a execução registrada em `resultados/avaliacao_local.json`, com o
gabarito de hash `645cab3473537fee7e0b4cf21a735a21bae3439ae66254b7989ec49319751a5a`.
Como cenário didático, considero um órgão com documentos de acesso restrito,
piloto de até 20 mil trechos e equipe pequena de desenvolvimento e suporte.
Essas são premissas de projeto, não dados fornecidos sobre uma instituição real.

Recomendaria **avaliar o multilingual-e5-small local como primeira opção para
esse piloto**, mantendo documentos e consultas na infraestrutura do órgão.
Na bateria pré-definida, ele acertou **5/8 na primeira posição (62,5%)**, com
**MRR 0,7708** e **0,3662 s** para gerar os vetores do acervo, indexar e executar
as oito consultas. A preparação consumiu outros **5,5350 s**, com os pesos já
em cache. Esses tempos mostram viabilidade para o pequeno ensaio em CPU;
não sustentam previsão de latência para 20 mil trechos ou usuários simultâneos.

O resultado não autoriza uso automático como fonte de decisões. Embora tenha
distinguido as duas modalidades de teletrabalho, o modelo colocou as férias em
segundo lugar e as diárias e a recuperação de arquivos em terceiro. A consulta
`Resolução 204/2026` também retornou a norma esperada apenas na terceira posição;
o filtro por tipo, número e ano identificou N08 diretamente. Para esse padrão de
citação, adotaria o filtro estruturado. Para perguntas abertas, manteria a
apresentação dos trechos e sua origem, com conferência humana.

O ChromaDB atende ao laboratório por dispensar um servidor separado. No piloto,
seria preciso atribuir responsáveis pela carga, controle de acesso, cópias e
atualização das normas. Se o órgão já tiver PostgreSQL administrado pela equipe,
avaliaria pgvector para reutilizar essa operação. O volume esperado deve ser
testado com documentos representativos; mudar o modelo exige reindexação.
Execução local evita a transmissão dos textos ao provedor de embeddings, mas
continua exigindo proteção do banco e dos artefatos de consulta.

**A comparação empírica com text-embedding-3-small está pendente**, pois não havia
`OPENAI_API_KEY` válida. Portanto, não afirmo superioridade de qualidade, custo ou
velocidade entre os dois. A recomendação é provisória e prioriza o sigilo sob as
premissas declaradas. Antes da adoção, completaria a medição OpenAI com acervo
autorizado, ampliaria o gabarito e mediria carga, memória e custo operacional.
Após nova execução, este parecer deve ser revisto à luz dos novos relatórios.
