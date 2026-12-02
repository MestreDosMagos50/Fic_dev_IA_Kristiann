# Aula 12 — Agentes e subagentes no OpenCode

## Ver pela interface

Abra a [tela da aula 12](../mini_lab/interface/aula12.html), também disponível
no menu lateral da interface da aula 10. Há abas de equipe, prazos, minutas e
execução. As minutas locais e as saídas de equipe/build ficam separadas por origem;
as delegações e pendências refletem a última execução registrada no snapshot.

Na pasta `aula_10`, use `bash mini_lab/abrir_interface.sh --aula12` para atualizar
os dados e abrir pelo servidor local. A página também funciona diretamente pelo
arquivo HTML, sem API. Para somente atualizar, use `--sem-abrir`.

**Referência atual: 08/10/2026**, conforme o exemplo da aula: um pedido URGENTE e três NO PRAZO. As execuções antigas de 26/11/2026 são preservadas e identificadas como históricas na interface.

A data da simulação está em `mini_lab/calendario/referencia.txt`. A calculadora usa essa data por padrão; `--referencia` permite testar outra data explicitamente.

**O registro de execução abaixo descreve a primeira preparação.** Se já executou novamente
no terminal, consulte a tela ou a pasta indicada por `evidencias/ultima_execucao.txt`
para o estado atual; as evidências anteriores são preservadas.

Continuação das aulas 10 e 11, dentro de `bloco_05_ia_agentes/aula_10/aula_12`.
Material analisado: apostila DOCX, slides **52–55** e todos os arquivos de
`material/Aula12-20261126T175636Z-1-001/Aula12/exemplos`.

O projeto está em [mini_lab/](mini_lab/). Há coordenador, três subagentes,
comandos para equipe e execução solo, ferramenta de prazos, medição por sessão,
quatro minutas locais e quadro semanal. Os exemplos originais estão preservados
em `exemplos_referencia/`, com hashes em [proveniência](evidencias/proveniencia.json).

**Validado localmente:** sete testes, 39 conferências das permissões resolvidas,
descoberta dos quatro agentes pelo OpenCode 1.19.6, integridade dos materiais e
estrutura das quatro minutas. Nenhuma minuta foi assinada ou enviada.

**Pendente:** execução concluída da equipe e do `build`, exportação de delegações
e comparação empírica de tokens, contexto e custo. As duas tentativas falharam
com `EPERM: operation not permitted, write` e timeout de 25 segundos. Os logs
estão em [evidencias/](evidencias/); [ultima_execucao.txt](evidencias/ultima_execucao.txt)
indica a pasta da tentativa mais recente. Não há consumo medido para preencher.

As [minutas](mini_lab/minutas/) e o [quadro semanal](mini_lab/relatorios/quadro-semanal.md)
foram preparados **localmente nesta tarefa**, sem atribuir sua autoria aos
subagentes. Todos os pareceres do OpenCode permanecem **PENDENTES**.
[Origem dos resultados locais](evidencias/origem_resultados_locais.json).

## Conferir sem API

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_10/aula_12
bash executar.sh
python3 executar_opencode.py agent list
```

Requisitos: Python 3.10+ com biblioteca padrão e o OpenCode já instalado na aula
10, em `../.tools/node_modules/.bin/opencode`. Não é necessário instalar pacotes.

## Executar as duas rodadas com API

Em um terminal que permita o funcionamento do OpenCode e acesso à API:

```bash
bash executar.sh --experimento
```

O lançador carrega a credencial autorizada de `aula_02/mini_lab/.env` somente em
memória, ou usa `OPENAI_API_KEY` já definida. Não cria nem copia `.env` nesta aula.
O comando usa a API. A tarifa conferida para o modelo escolhido é US$ 0,20 por
milhão de tokens de entrada, US$ 0,02 de cache e US$ 1,20 de saída; consulte a
[tabela oficial, Standard pricing data](https://developers.openai.com/api/docs/pricing.md)
antes de repetir e atualize `evidencias/precos_conferidos.json` se necessário.

Cada execução cria uma nova pasta em `evidencias/execucao_*`. O roteiro arquiva
as saídas anteriores, começa cada rodada sem minutas, preserva os resultados de
cada modo e restaura as saídas anteriores ao terminar. As rodadas usam os mesmos
pedidos, calendário, referência **08/10/2026** e modelo **gpt-5.6-luna**; o `build`
tem `task: deny`. Assim, a comparação não mistura modelos com tarifas diferentes.

O roteiro guarda stdout e stderr, procura o identificador real de sessão,
executa `opencode export` para a principal e suas filhas, registra cada prompt e
retorno de `task` e produz `consumo.json`, `consumo.md` e `comparacao.md` quando
existirem exportações. Se não houver sessão, registra a ausência. O código de
saída será 1 enquanto a comparação estiver incompleta.

Para abrir o projeto ou executar somente a equipe:

```bash
python3 executar_opencode.py
python3 executar_opencode.py run --command rotina-semanal
```

Esses comandos diretos usam as pastas atuais e podem sobrescrever minutas de
mesmo nome. Use o roteiro de experimento para preservar cada rodada.

## Medir uma exportação

```bash
python3 executar_opencode.py export ID_REAL_DA_SESSAO > /tmp/sessao-aula12.json
python3 mini_lab/ferramentas/medir_sessao.py ID_REAL_DA_SESSAO
```

Para análise offline, passe o caminho de um JSON real exportado; guarde cada
filha como `ID_DA_FILHA.json` na mesma pasta. O roteiro faz isso automaticamente.
O medidor identifica o agente pelas mensagens, soma texto e raciocínio conforme
o formato do OpenCode 1.19.6, evita duplicar filhas reutilizadas e não atribui
custo zero a modelo desconhecido ou sessão sem uso. Contexto final é a estimativa
da entrada mais saída da última chamada, não a soma dos contextos dos agentes.

Veja [RESOLUCAO.md](RESOLUCAO.md) para análise, critérios e limites. A configuração
usa `agent`, `permission`, `bash` e `task` da versão V1 instalada e da apostila.
A [documentação atual dos agentes](https://opencode.ai/docs/agents/) também
apresenta a sintaxe V2; não substitua o JSON desta aula sem migrar a versão.
