# Análise dos arquivos que acompanham a aula 05

Fonte: `Downloads/exemplos-20261113T182209Z-1-001.zip`, fornecido pelo usuário.
Os oito arquivos foram preservados sem alteração em `aula_05/exemplos_referencia/`.
`PROVENIENCIA.json` registra o SHA-256 do ZIP e de cada arquivo extraído.

| Arquivo | O que demonstra | Aplicação na solução |
|---|---|---|
| `ouvidoria.py` | Três especialistas, modelo compartilhado e carregador de manifestações | `src/equipe.py` define três especialistas de compras e gestão documental, com limites explícitos de atuação |
| `manifestacoes.json` | Seis manifestações; os comentários informam nomes e protocolos fictícios | Os seis casos do laboratório continuam identificados como fictícios; os gabaritos ficam fora dos prompts |
| `exemplo01.py` | `manager_llm`, tarefas sem agente e eventos da ferramenta de delegação | Mesma estrutura, registrando `task_id` e `task_name` do próprio evento para evitar associação por variável global |
| `exemplo02.py` | `manager_agent`, regra da casa na história e gerente fora dos especialistas | Comparação com os mesmos especialistas e tarefas; o painel apresenta as delegações registradas |
| `exemplo03.py` | `Flow[Pedido]`, protocolo, classificação, resposta e `plot` | Estado Pydantic com rótulos limitados por `Literal`, duas partidas na versão completa e diagrama preservado |
| `exemplo04.py` | Três rótulos no roteador, um ouvinte por ramo e junção `or_` | Os caminhos são pública, tarja e restrita; há versão com classificador por regra, medida no desafio |
| `exemplo05.py` | `and_`, Crew sequencial dentro do Flow, `inputs`, `context` e consumo | A etapa restritiva chama análise e redação. O estado guarda o consumo de cada revisão |
| `exemplo06.py` | `human_feedback`, ajuste/aprovação, padrão conservador e SQLite | Pausa durável, parecer pela interface, retomada por `from_pending`/`resume` e confirmação de `load_state` |

Os exemplos 01 e 02 usam apenas M1, M2 e M6. O Mini LAB pede seis manifestações
do setor, e por isso nossa comparação usa os seis casos próprios do laboratório.
Os exemplos 03–06 usam M3, M4 e M5 do conjunto do professor. Na adaptação, os
três pedidos documentais são M2, M3 e M4; IDs iguais não significam casos iguais
entre os dois conjuntos.

`and_` significa que ambas as partidas terminaram; ele não testa se o resultado
booleano da conferência foi verdadeiro. A solução valida `requisitos_ok` antes de
classificar. Isso impede que uma conferência negativa apenas sincronize a etapa
seguinte e deixe o pedido continuar.

O histórico `human_feedback_history` é atributo do runtime, separado do estado.
Na solução ele é copiado para `Pedido.pareceres` e conferido no banco depois da
retomada em novas instâncias. O método `enviar` do exemplo 06 apenas altera
`enviada=True` e imprime uma mensagem; ele não integra um serviço de envio.
O painel também não envia respostas: a aprovação é local, dentro do exercício.

Na versão instalada do CrewAI, a visualização omite uma aresta que retorna
diretamente ao mesmo roteador de revisão. A etapa `registrar_ajuste` torna o laço
visível no diagrama e guarda a orientação antes da nova redação.

## Desafio opcional finalizado no modo sem API

`src/desafio.py` executou o classificador Python nos três pedidos documentais:
**3 acertos em 3 casos e zero chamadas HTTP na classificação**. O registro está
em `resultados/desafio/regra.json`, com o hash dos dados e os tempos medidos.

A substituição usa fatos estruturados já conferidos: restrição formal prevalece,
depois dados pessoais, depois versão publicável. Metadados insuficientes seguem
para revisão. Não é um classificador de texto por palavras-chave.

O painel permite executar `Comparar com modelo`, usando os mesmos três casos.
Essa comparação ainda depende de rede disponível: a resolução de DNS da OpenAI
continuou falhando neste ambiente. Portanto, uma chamada economizada por pedido
é a estimativa do classificador; não foi apresentada como economia medida.
A geração da resposta e a interpretação dos pareceres têm consumo independente.

## Interface de compreensão e execução

O painel tem quatro áreas: percurso visual do Flow; modelo versus regra;
delegações; e leitura dos seis exemplos originais. Há três formas de uso:

1. **Prévia HTML:** abre diretamente no navegador, com simulação em JavaScript e
   pareceres guardados apenas no armazenamento local do navegador.
2. **Painel Python, modo didático:** executa o Flow real, pausa para revisão e
   grava no SQLite. A minuta é produzida em código; a equipe OpenAI não é chamada.
3. **Painel Python, modo OpenAI:** executa os modelos e a equipe, registra chamadas
   reais e permite revisar a minuta pelo mesmo painel.

Os testes verificam o ciclo didático completo sem substituir a lógica de aprovação
por mocks: abrir, pausar, ajustar, recriar a instância, aprovar e ler o histórico
no SQLite. Testes separados verificam as rotas do servidor e os formulários
JavaScript. A inspeção visual no Chrome não pôde ser concluída: o sandbox bloqueou
a criação do socket usado pelo navegador. O servidor HTTP também precisa ser
iniciado no terminal do computador, fora deste ambiente restrito.
