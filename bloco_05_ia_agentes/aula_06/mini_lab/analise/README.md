# Análise da aula 06 e dos exemplos

O material ensina a construir um agente com funções Python comuns e usar seu objeto de resposta para conferir fontes e consumo. O Mini LAB exige adaptar esse mecanismo ao setor, comparar comportamentos, tratar falhas e entregar uma revisão de minutas com conferência humana. Copiar apenas o formulário ou o agente pronto cobre parte da implementação, mas não produz as evidências pedidas.

Foram examinados o PDF de 67 páginas, o texto do DOCX e os slides do PPTX, além dos 12 arquivos de exemplos. O enunciado coincide nas páginas/slides 60–62 e no DOCX. Os dois MP4 não foram transcritos nem analisados quadro a quadro; a implementação segue o enunciado escrito e o código fornecido.

## Aproveitamento dos arquivos

| Original | Contribuição e adaptação |
|---|---|
| `ferramentas_comuns.py` | Modelo de quatro funções puras. Adotamos dados de compras, JSON com fonte, validação de intervalos, datas estritas e Decimal para valores. |
| `exemplo01.py` | Leitura de ferramentas, argumentos e métricas. Adaptada para registros JSON por caso e projeção apenas de dados medidos. |
| `exemplo02.py` | Três repetições por configuração e inspeção da data do cálculo. A solução também verifica se o retorno da consulta já estava disponível. |
| `exemplo03.py` | Portabilidade. `portabilidade.py` implementa a gravação de argumentos e retornos em ambos os frameworks. |
| `exemplo04.py` | Experimentos de docstrings, CPF no debug e erro de API. Adaptados com isolamento do coletor, máscara de CPF brasileiro e erro por modelo inexistente. |
| `exemplo05.py` | Tempo, custo e eventos de progresso. Integrados ao executor das três minutas e ao formulário. |
| `revisor.py` | Implementação de referência. Serve de comparação para o esqueleto, sem ser tratada como resultado próprio. |
| `revisor_esqueleto.py` | Os cinco TODO foram implementados: manual, dados pessoais, legibilidade, instrução e construção do agente. |
| `app_revisor.py` | Estrutura do formulário preservada conceitualmente, com tratamento de erro, estado da edição, confirmação e download do texto ajustado. |
| `consultas.json` | Base para os oito casos adaptados, inclusive encadeamento e pedido sem dados suficientes. |
| `minutas.json` | Base das três minutas adaptadas, distribuídas entre e-mail e despacho; defeitos anotados previamente. |
| `resultado_frameworks.json` | Medição fornecida pelo professor; preservada como referência, sem reutilização como evidência da solução. |

## Ajustes necessários

O `load_dotenv(BASE.parents[2] / '.env')` dos exemplos aponta para outro destino na árvore recebida. A solução resolve o repositório a partir de `config.py` e lê explicitamente o `.env` da aula 02, preservando precedência das variáveis exportadas e da configuração local.

O revisor original assume que a execução sempre produz conteúdo e métricas válidos. Agora o caminho sem streaming verifica o status; o caminho por eventos recusa erro, cancelamento, pausa e ausência do evento final. O contrato é validado e a omissão de ferramentas obrigatórias impede mostrar uma revisão como concluída. Mensagens técnicas não são entregues ao cidadão.

O formulário original não explicita uma confirmação antes do download. O novo formulário exige a conferência, mantém ajustes na sessão, invalida a confirmação após editar e remove resultados anteriores quando uma nova revisão falha. Usamos um agente por envio, evitando compartilhar um objeto mutável entre usuários.

As funções originais têm limitações úteis para discutir em aula: dias negativos não são recusados no calendário; a busca de normas é uma heurística por palavras; os juros usam índice fixo fictício; um decreto é explicitamente hipotético; descrições resumidas de leis não estabelecem sua aplicação ao caso. A solução troca a consulta normativa por um manual didático declarado. Não transforma essas referências em orientação jurídica do setor.

Na planilha original, o total é calculado com parcelas ainda não arredondadas. Para R$ 4.800,00 e cinco meses, ele pode ser mostrado como R$ 5.244,77, enquanto as três parcelas exibidas somam R$ 5.244,76. A implementação usa arredondamento de cada parcela com `Decimal` e totaliza os centavos exibidos: **R$ 4.901,65 + R$ 245,08 + R$ 98,03 = R$ 5.244,76**. É uma regra contábil escolhida para o exercício, não mudança de tarifa ou cobrança oficial. Sem atraso, esta solução não aplica multa.

## Correspondência com a avaliação

| Critério | Implementação | Evidência disponível agora |
|---|---|---|
| Cinco perguntas e fontes | Tabela no README do minilab | Mapeamento proposto, sem frequência real medida |
| Três a quatro funções puras, documentadas e testadas | `ferramentas.py` | Execução isolada e testes locais |
| Oito atendimentos com fontes, argumentos, chamadas e custo | `assistente.py`, `auditoria.py`, etapa atendimento | Oito entradas preparadas; execução de modelo pendente |
| Encadeamento 3× com e 3× sem paralelo | Etapa paralelismo | Executor pronto; comportamento de modelo pendente |
| Duas docstrings em perguntas dependentes | Etapa docstrings | Duas perguntas × três repetições por versão; medição pendente |
| CPF fora do debug, protocolo preservado | `privacidade.py`, etapa verificações | Máscara local testada; guardrail e logs reais pendentes |
| Erro de API interceptado pelo status | `auditoria.py`, `revisor.py`, etapa verificações | Fronteira testada com dublês; provocação na API pendente |
| Dois tipos de documento e três revisões | `ferramentas_redacao.py`, `revisor.py`, dados/minutas | Manual e dados prontos; revisões de IA pendentes |
| Conferência dos avisos | CSV com 12 faltas, `conferir.py` | 12 itens pendentes; sem parecer humano inventado |
| Formulário com progresso e edição | `painel.py`, `app_revisor.py` | Streamlit AppTest com demonstrações locais e revisão de teste; servidor não abriu no sandbox |
| Desafio opcional | `portabilidade.py` | Leitores de auditoria testados; agentes alternativos não executados |

A separação entre código implementado e comportamento medido é necessária: testes locais de dublês não comprovam escolhas de ferramentas de um LLM. A instalação do Agno e a rede devem estar disponíveis para concluir as medições.

## Interface guiada

A atividade foi movida para `bloco_05_ia_agentes/aula_06`, mantendo dados, exemplos e resultados. `painel.py` apresenta um percurso de estudo: fontes, atendimento, verificações, revisor e resultados. `demonstracao.py` usa as funções do exercício em oito casos de catálogo e sugestões preparadas para as três minutas. O roteiro exibe uma etapa por vez, com a data transferida do protocolo para o calendário.

O modo de demonstração pode ser aberto sem Agno e sem chave; o script instala apenas as dependências da tela quando necessário. O modo OpenAI permite consultas e revisões de texto livre e as medições completas. Os registros identificam seu modo, e o texto editado sobrevive à navegação entre seções. A conferência das faltas preanotadas também pode ser feita e salva pela interface, sem assumir que o servidor já aprovou o texto.

Os percursos foram verificados com Streamlit AppTest: 38 testes aprovados e um teste do guardrail pulado por falta do SDK. A tentativa de iniciar o painel local chegou à abertura do servidor e recebeu `PermissionError` ao criar o socket; o log está em `../resultados/tentativa_painel.txt`. A aparência final no navegador não foi inspecionada neste ambiente.

## Referências técnicas

- [PDF original da aula](../../../../material/Aula06-20261116T175609Z-1-001/Aula06/Aula-06-Introducao-Agno.pdf), páginas 15–18, 23–45 e 48–62.
- [Agno: execução e eventos](https://docs.agno.com/agents/running-agents): referência para `run`, eventos de ferramenta e eventos terminais.
- [Agno: PIIDetectionGuardrail](https://docs.agno.com/guardrails/included/pii): padrões customizados ampliam os padrões de fábrica; desabilitar os padrões de telefone evita tratar protocolos de dez dígitos como telefones.
- [Agno: OpenAIChat](https://docs.agno.com/reference/models/openai): parâmetros de modelo, `request_params`, timeout e cliente.

A documentação online foi consultada em 16/11/2026. O código segue a API mostrada no material para Agno 3.0.9; a instalação dessa versão permaneceu pendente. Os hashes em `../proveniencia.json` permitem conferir a preservação dos exemplos.
