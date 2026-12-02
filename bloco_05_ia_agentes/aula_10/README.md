# Aula 10 — Ambiente de desenvolvimento com agentes: OpenCode

## Continuação — Aula 12

A [aula 12 sobre agentes e subagentes](aula_12/README.md) está em `aula_12/`,
com coordenador, três especialistas, comandos, medição e comparação com `build`.
Quatro minutas e prazos foram conferidos localmente. A execução com o modelo e
a medição real permanecem pendentes: as duas tentativas registraram `EPERM`.

## Continuação — Aula 11

A [aula 11 sobre skills e MCP](aula_11/README.md) está organizada em `aula_11/`,
com servidor de duas ferramentas, skill, manual, dados fictícios e evidências.
O README da continuação distingue as validações concluídas das etapas que
dependem de executar o OpenCode em um terminal sem as restrições desta sessão.


## Interface para entender a aula

[Abra a interface de conversa](mini_lab/interface/index.html) e avance pelas cinco etapas, use as perguntas sugeridas ou pergunte sobre os temas da aula. O painel mostra os resultados reais, os motivos dos descartes e os arquivos de evidência.

```bash
bash mini_lab/abrir_interface.sh
```

A interface começa pela preparação, instalação e configuração do OpenCode. O modo **Conversar com OpenCode** aceita perguntas livres e usa API pelo tutor sem ferramentas; o modo **Explorar roteiro** usa respostas preparadas sem API. O lançador inicia o servidor local; mantenha o terminal aberto. Para atualizar apenas o snapshot, acrescente `--sem-abrir`. [Como funciona](mini_lab/interface/README.md).

Material analisado: DOCX, apresentação e exemplos de `material/Aula10-20261124T175941Z-1-001/Aula10`. O minilab está nos slides **61–63**.

A [solução do minilab](mini_lab/README.md) reaproveita os scripts de consolidação e ofícios da aula, com correções, verificador criado pelo OpenCode, testes e análise. Os exemplos originais estão em `exemplos_referencia/`, com hashes em `PROVENIENCIA.json`.

Para gerar e conferir os resultados:

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_10
bash executar.sh
```

Resultado validado: **505 registros = 502 válidos + 3 descartados**, 24 servidores, cinco alertas, 21 dias úteis e três ofícios. Consolidado, inconsistências e relatório coincidem byte a byte com os exemplos. **Nove testes de regressão passaram.**

[Relatório gerado](mini_lab/saida/relatorio_2026-09.md) · [Análise](mini_lab/analise/ANALISE.md) · [Conferência manual](mini_lab/analise/CONFERENCIA_MANUAL.md) · [Revisão do init](mini_lab/analise/REVISAO_INIT.md) · [Ambiente](evidencias/checagem_ambiente.txt) · [Estatísticas de custo](evidencias/custo_opencode_stats.txt).

OpenCode 1.19.6 e uv 0.13.9 foram instalados somente em `.tools/`. O VS Code foi verificado fora do sandbox; as dependências não alteraram o Python do sistema. A credencial da aula 02 foi usada pelo lançador externo, sem cópia para esta aula.

As etapas do OpenCode foram feitas pela CLI, incluindo `run --command init`, Plan e Build. A primeira tentativa de init parou por permissão e foi concluída na mesma sessão sem shell. A análise identifica também as tentativas que usaram diretório incorreto e o erro de nomes de ofícios encontrado pelo critério de aceite.

A documentação pública atual descreve mudanças para V2, enquanto a versão instalada usa a sintaxe V1 do material; por isso a configuração preserva `permission`/`bash`: [permissões oficiais](https://opencode.ai/docs/permissions/), [CLI oficial](https://opencode.ai/docs/cli/).

## Abrir o OpenCode no terminal

O comando `opencode` está disponível em `~/.local/bin` e abre o projeto configurado desta aula, com a credencial carregada pelo lançador externo. Para atualizar um terminal que já estava aberto:

```bash
source ~/.bashrc
opencode --version
opencode
```

O executável original continua instalado em `.tools/node_modules/.bin/opencode`. O comando do usuário apenas encaminha os argumentos ao lançador `executar_opencode.py`; nenhuma chave foi copiada para o comando ou para o perfil do shell.
