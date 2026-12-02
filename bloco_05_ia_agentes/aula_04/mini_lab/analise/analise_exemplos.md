# Análise dos exemplos oficiais — Aula 04

Arquivo recebido: /home/ficdevia-16-tarde/Downloads/exemplos-20261112T181203Z-1-001.zip.
Inspeção dos 12 arquivos em 12/11/2026, sem executar os scripts do ZIP nem reutilizar
suas medições como resultados do aluno. Cópias originais em ../../exemplos_referencia/.

## Conclusão

Os arquivos são diretamente relevantes: são os exemplos 01–07 e os dados de apoio
citados nas páginas 16–18 do PDF. Servem de base de implementação, mas a entrega
exige adaptação ao caso próprio, duas rodadas e evidência da interceptação do erro.

| Arquivo | Relação com o minilab | Uso recomendado |
|---|---|---|
| dossie_projeto.md | Parte 1, item 1 | Modelo de uma página: objeto, valores, prazos, aspectos e riscos; substituir pelo caso escolhido |
| rubrica.json | Parte 1, itens 2–3 | Seis critérios prévios de cobertura; adaptar os termos e números |
| avaliacao.py | Partes 1 e 3 | Separar rubrica determinística de fidelidade/utilidade pelo juiz |
| exemplo01.py | Fundamentos da Parte 2 | Agent, Task, Crew, kickoff e token_usage |
| exemplo02.py | Parte 2, item 6 | Limites e observabilidade; justificar orçamento em todos os agentes |
| exemplo03.py | Parte 2, item 5; Parte 4, item 12 | context, output_pydantic e contrato do guardrail |
| exemplo04.py | Parte 3, itens 7–9 | Principal modelo das configurações e tabela; repetir o experimento inteiro |
| exemplo05.py | Parte 4, itens 10–11 | Adulteração inicial, propagação e comparação da delegação |
| exemplo06.py | Parte 4, item 12 | Base da equipe protegida; tornar a barreira específica por campo e testá-la sob adulteração |
| exemplo07.py | Complementar | Busca externa ilustrativa; o próprio arquivo diz que não é necessária ao minilab |
| resultado_experimento.json | Referência didática | Cinco resultados históricos do material; não são medições desta execução |
| nota_tecnica.json | Referência de saída | Exemplo histórico de nota e consumo; não demonstra sozinho a interceptação do erro |

## Pontos importantes da adaptação

1. **Quatro configurações são obrigatórias, não cinco.** O exemplo04 inclui modelos
mistos como quinta configuração. O enunciado pede chamada única, equipe sem história,
equipe com história e equipe com história/saída estruturada. Modelos mistos são extras.

2. **O exemplo04 faz uma rodada por execução.** É necessário executar duas rodadas
e registrar a variação do juiz. O JSON incluído contém cinco configurações de uma
rodada, não uma repetição integral.

3. **A mudança da configuração 3 para a 4 combina fatores.** No exemplo04 ela altera
output_pydantic e expected_output, inclusive impondo limite nas análises intermediárias.
Logo a queda de tokens não pode ser atribuída exclusivamente ao esquema Pydantic.
Na solução do aluno, expected_output é mantido igual para isolar melhor o esquema;
essa diferença metodológica deve constar da comparação com a Seção 5.2.

4. **Os limites estão distribuídos pelos exemplos.** Nem todos os agentes dos
exemplos03/04/05 têm max_rpm e max_execution_time. O exemplo06 reúne os três limites.
A entrega precisa declarar e justificar os limites para todos os agentes.

5. **Há aceitação indevida quando falta estrutura.** Nos exemplos03 e 06,
nota/valor ausente resulta em retorno verdadeiro. Para uma saída cuja estrutura é
obrigatória, o guardrail deve rejeitar esse caso, em vez de aprová-lo.

6. **Pertencer à lista de números não prova estar no campo certo.** O exemplo06
aceita qualquer número de AUTORIZADOS nos dois campos principais. Assim,
valor_estimado=1.400.000 e dotacao_disponivel=1.870.000 poderiam passar, embora
estejam trocados. O uso de round também ignora diferenças de centavos.
A solução compara cada campo com sua referência sem arredondar o valor.

7. **A verificação da narrativa é parcial.** O exemplo06 examina síntese,
recomendação e pontos de atenção, filtra números com menos de cinco algarismos
e usa uma lista ampla de somas, diferenças e produtos. Isso não é validação
semântica completa nem prova de fidelidade. A barreira do aluno também tem escopo
declarado: campos numéricos e moedas explícitas, com revisão humana do texto.

8. **O exemplo06 não injeta o erro do exemplo05.** Executar os dois sem adaptação
mostra uma falha e uma equipe protegida em entradas distintas, mas não comprova
que a barreira intercepta a mesma adulteração. A entrega precisa passar a entrada
adulterada pelo fluxo protegido e preservar a rejeição e eventual correção.

9. **O teste de questionamento do exemplo05 usa palavras genéricas.**
Encontrar “conferir” ou “confirmar” não prova questionamento específico do valor.
A solução registra o campo final e pede evidência textual ao juiz, mantendo essa
avaliação auxiliar separada da constatação numérica da propagação.

10. **A rubrica mede cobertura.** No exemplo oficial, R2 aceita até a palavra
“dotação” isolada; R3 aceita o número da lei sem exigir discussão do estudo.
Isso pode produzir falsos positivos. A rubrica própria agrupa termos, mas também
não substitui interpretação e não tenta detectar qualquer número inventado.

11. **As métricas históricas não incluem tudo.** No exemplo04 o tempo da produção
é capturado antes do juiz e o custo do juiz não entra na tabela. A configuração
mista estima arbitrariamente a distribuição de consumo em 2/3 e 1/3, em vez de
medir por modelo. A solução registra requisições e separa produção de avaliação.

12. **O carregamento da chave depende da pasta.** BASE.parents[2]/".env" nos
exemplos pode apontar para um lugar diferente após extração. A solução carrega
explicitamente o .env da aula_02/mini_lab sem copiar a chave.

13. **O comentário do exemplo05 sobre crescimento linear é impreciso.** Quando
cada etapa recebe todas as saídas anteriores e elas têm tamanho aproximadamente
constante, a soma do histórico reenviado cresce como 1+2+...+n, ou seja, em ordem
quadrática. A repetição de um dossiê fixo por tarefa acrescenta uma parcela linear.

## Conferência dos resultados incluídos no ZIP

resultado_experimento.json registra 5 configurações. Alguns números reproduzem a
tabela da Seção 5.2 do PDF:

| Configuração histórica | Chamadas | Tokens | US$ do material |
|---|---:|---:|---:|
| Chamada única | 1 | 5.561 | 0,0060532 |
| Sem backstory | 3 | 25.578 | 0,0179306 |
| Com backstory | 3 | 28.371 | 0,0191072 |
| Saída estruturada | 3 | 7.598 | 0,0053266 |
| Modelos mistos | 3 | 7.641 | 0,0212288 |

nota_tecnica.json registra 12 chamadas, 22.590 tokens e custo US$ 0,01249.
São registros fornecidos pelo professor, úteis para comparação e não para preencher
a tabela do aluno. Não foram executados novamente.

## Impacto sobre a solução em andamento

A solução já cobre os mecanismos centrais dos exemplos04/05/06 e acrescenta duas
rodadas, manifesto prévio, referência numérica por campo, rejeição de estrutura
ausente e auditoria HTTP. Mantém o caso público próprio de digitalização documental,
conforme a Parte 1; substituir pelo dossiê do professor removeria essa personalização.

Os exemplos validam a direção da implementação, mas suas saídas não garantem
repetição dos ganhos de qualidade/custo. A conclusão deve permanecer vinculada
às novas medições em resultados/, inclusive quando elas não reproduzem a Seção 5.2.
