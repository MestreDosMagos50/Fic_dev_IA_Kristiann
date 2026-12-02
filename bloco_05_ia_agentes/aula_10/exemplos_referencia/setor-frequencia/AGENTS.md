# Consolidação de Frequência — Coordenadoria de Gestão de Pessoas

## Contexto

Este projeto pertence à Coordenadoria de Gestão de Pessoas de uma secretaria de
estado de Mato Grosso. Todo mês, cinco unidades regionais enviam a planilha de
frequência dos seus servidores, cada uma em um formato diferente. Os scripts
deste projeto consolidam as planilhas, apontam inconsistências e geram os
documentos que a coordenadoria envia às unidades. Quem usa os resultados são
servidores do setor, não programadores: mensagens e relatórios devem ser claros
para quem não lê código.

## Onde ficam as coisas

- `dados/entrada/` — planilhas recebidas das unidades, exatamente como chegaram
- `dados/unidades.csv` — cadastro das unidades, com responsável e e-mail
- `modelos/` — modelos de documentos oficiais, com marcadores entre chaves
- `scripts/` — programas Python do setor
- `saida/` — tudo o que os scripts geram; pode ser apagado e gerado de novo

## Regras de negócio

- O mês de referência é informado no formato AAAA-MM (exemplo: 2026-09)
- Dias úteis são de segunda a sexta-feira, exceto feriados nacionais; em setembro de 2026, o feriado é 07/09
- Situações válidas: `P` presente, `F` falta injustificada, `FJ` falta justificada, `AT` atestado médico; planilhas que usam palavras devem ser convertidas para esses códigos
- Servidor com 3 ou mais faltas injustificadas (`F`) no mês é sinalizado para a chefia
- Unidade que não enviou a planilha, ou enviou com inconsistência, recebe ofício de pendência gerado a partir de `modelos/oficio_pendencia.md`

## Convenções de código

- Python 3.12 com a biblioteca padrão; para ler `.xlsx`, use `openpyxl` por meio de `uv run --with openpyxl`, nunca `pip install`
- Variáveis, funções, comentários e mensagens em português
- Todo script recebe o mês de referência como argumento, por exemplo: `uv run --with openpyxl python3 scripts/consolidar_frequencia.py 2026-09`
- Arquivos de saída em UTF-8; CSV separado por ponto e vírgula, para abrir direto no Excel em português
- Inconsistências (linha duplicada, matrícula vazia, data fora do mês, situação desconhecida) não interrompem o processamento: são registradas em `saida/inconsistencias_AAAA-MM.csv`, com a unidade, a linha e o motivo

## Dados pessoais

- As planilhas trazem nome e matrícula de servidores; para entender o formato de um arquivo, leia apenas o cabeçalho e as primeiras linhas (`head -5`), nunca o arquivo inteiro
- O processamento dos dados é feito pelos scripts, na máquina; não transcreva nomes nem matrículas na conversa, nos comentários do código ou em mensagens de commit, e use contagens nos resumos

## O que o agente não pode fazer

- Alterar, mover ou apagar qualquer arquivo de `dados/`
- Enviar e-mails ou acessar sistemas externos; ofícios são gerados como arquivos, para conferência e assinatura humanas
- Ler o arquivo `.env`
- Instalar pacotes ou programas sem perguntar antes

## Verificação

- Depois de criar ou alterar um script, execute-o com o mês 2026-09 e confirme que a pasta `saida/` foi gerada sem erro
- Confira a conta: registros lidos = registros válidos + registros descartados como inconsistência
