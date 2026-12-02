# Aula 11 — Skills e MCP no OpenCode

Continuação da aula 10, organizada nesta subpasta sem alterar seu minilab de frequência.
Material analisado: `material/Aula11-20261125T193136Z-1-001/Aula11`, apostila DOCX,
slides **47–49** e exemplos Python/JSON. O caminho com a data de 24/11 citado no
pedido corresponde à aula 10; o material da aula 11 disponível está datado de 25/11.

A solução está em [mini_lab/](mini_lab/). Foram aproveitados os **14 protocolos
fictícios** e as regras de prazo dos exemplos. Foram acrescentados uma skill de
resposta ao cidadão, seu manual, a proteção dos dados, validações de argumentos,
testes e o registro reproduzível das três sessões.

**Verificado:** oito testes de regras passaram; consultas e `ToolError` foram
executados diretamente; a skill foi descoberta pelo OpenCode; as regras `deny`
aparecem na configuração resolvida; os dados coincidem com os originais.
**Pendente de execução em terminal sem as restrições desta sessão:** teste completo
do transporte MCP, confirmação de conexão e três sessões concluídas com o modelo.
O OpenCode registrou timeout e `EPERM`; os registros em [evidencias/](evidencias/)
identificam as tentativas, sem tratá-las como sucesso.

```text
aula_11/
├── exemplos_referencia/          exemplos preservados do material
├── evidencias/                   enunciado, testes, configuração e tentativas reais
├── executar.sh                   testes locais e cliente MCP sem IA
├── executar_opencode.py          lançador com a chave autorizada da aula 02
├── registrar_sessoes.py          três pedidos, eventos originais e ações anotadas
├── RESOLUCAO.md                  critérios, análise e justificativa da Parte 5
└── mini_lab/
    ├── AGENTS.md                 oito linhas de regras gerais
    ├── opencode.json             servidor local e permissões
    ├── servidor_protocolo.py      consulta individual e listagem de pendências
    ├── exemplo01.py              cliente SDK sem modelo, incluindo erros
    ├── requirements.txt
    ├── dados/                    protocolos e tabela fictícia de prazos
    ├── testes/                   testes de negócio e argumentos
    ├── respostas/                destino das minutas do agente
    └── .opencode/skills/resposta-ao-cidadao/
        ├── SKILL.md
        └── manual-de-redacao.md
```

## Executar

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_10/aula_11
bash executar.sh
```

O ambiente `.venv` já foi preparado localmente. Para recriá-lo em outra máquina:

```bash
cd mini_lab
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/mcp version
```

Foi usado **MCP SDK 1.30.0**, disponível no cache local, com `FastMCP` importado como
`MCPServer`. A apostila usa o SDK 2.3.0; o servidor contém importação compatível com
as duas versões, mas o cliente de teste e as dependências desta resolução estão
fixados na versão 1.30.0 efetivamente instalada. Esta diferença está documentada,
e não é apresentada como uma instalação do SDK 2. O Python 3.13.18 já instalado
foi usado porque a extensão `pydantic-core` do cache foi compilada para ele.

Para verificar o OpenCode instalado na aula 10 e repetir as sessões:

```bash
mini_lab/.venv/bin/python executar_opencode.py debug skill
mini_lab/.venv/bin/python executar_opencode.py debug agent build
mini_lab/.venv/bin/python executar_opencode.py mcp list
mini_lab/.venv/bin/python registrar_sessoes.py
```

O último comando usa a API e atualiza os arquivos `sessao_*.jsonl`,
`sessao_*.acoes.json` e `sessoes_anotadas.md`. A chave é carregada em memória do
`.env` autorizado de `bloco_05_ia_agentes/aula_02/mini_lab`; não é copiada para a
aula 11. Também é possível definir `OPENAI_API_KEY` no ambiente.

Para abrir uma sessão interativa do projeto:

```bash
mini_lab/.venv/bin/python executar_opencode.py
```

As datas relativas dependem do dia da execução. `dias=5` marca alertas na lista,
sem ocultar os demais protocolos abertos. Protocolos aguardando documentação
aparecem suspensos; a data nominal não informa quando a contagem será retomada.

Documentação consultada: [SDK MCP v1](https://py.sdk.modelcontextprotocol.io/v1/),
[SDK MCP v2](https://py.sdk.modelcontextprotocol.io/),
[skills do OpenCode](https://opencode.ai/docs/skills/) e
[permissões do OpenCode](https://opencode.ai/docs/permissions/).
O OpenCode local é **1.19.6**, por isso o JSON usa a sintaxe V1 `permission`/`bash`
do material; a documentação pública atual também descreve a sintaxe V2.
