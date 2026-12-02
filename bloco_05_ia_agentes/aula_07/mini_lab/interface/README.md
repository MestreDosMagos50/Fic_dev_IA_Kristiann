# Interface guiada da aula 07

Protótipo local em HTML, CSS e JavaScript, sem dependências externas e sem servidor. Exibe um retrato dos arquivos em `mini_lab/resultados/` e os códigos originais dos exemplos 01 a 04.

Na pasta `mini_lab`, execute:

```bash
bash abrir_interface.sh
```

O script atualiza `interface/dados.js` e abre `interface/index.html` no navegador. Se o navegador não abrir automaticamente, abra esse arquivo pelo gerenciador de arquivos. O retrato atual já está incluído; abrir `index.html` diretamente também funciona.

## Um percurso sugerido

1. **Visão geral:** confira a execução selecionada e os acertos de cada estratégia.
2. **Entenda o minilab:** clique nas seis etapas para relacionar objetivo, código e evidência.
3. **Exemplos 01 a 04:** selecione o exemplo e uma etapa à esquerda. O código original aparece com o trecho correspondente destacado; entrada, saída e limites são explicados abaixo.
4. **Compare as estratégias:** alterne entre acertos, tokens, custos e chamadas; examine a evolução do contexto e a estimativa de ponto de virada.
5. **Conversa por turno:** escolha A/B/C/D/E, avance pelos 14 turnos e abra o gabarito. Veja a origem do fato e quais turnos compõem o histórico direto.
6. **Privacidade e exclusão:** avance pelas cinco etapas da prova. Observe separadamente as memórias extraídas e o diagnóstico no histórico.
7. **Falhas e decisões:** compare a resposta entregue ao segundo cidadão, leia a regra de identidade e confira o expurgo nas três tabelas.

O seletor no topo alterna entre rodadas reais, simulações e tentativas incompletas. A interface prefere a rodada OpenAI concluída mais recente. Os resultados não são misturados: a rodada OpenAI de 17/11, 18:30 UTC, por exemplo, não extraiu memórias de usuário; as rodadas locais usam memórias inseridas explicitamente para testar exclusão.

## Atualizar depois de uma execução

Depois de rodar `executar.py`, abra novamente pelo script. Ou use:

```bash
python3 interface/exportar.py
```

Recarregue a página no navegador. A exportação lê uma lista explícita de JSON e arquivos de código, sem acessar `.env`, credenciais ou bancos. A interface não executa exemplos, não chama a OpenAI, não apaga dados e não instala uma rotina de cron. Os controles reproduzem as evidências já salvas. O botão de download exporta o JSON da rodada selecionada.

## Validação

```bash
node interface/testes.js
python3 -m unittest discover -s interface -p 'testes_exportacao.py' -v
```

9 testes JavaScript passaram: renderização de todas as telas e rodadas, exemplos, navegação e controles com DOM simulado, correspondência das respostas, ausência de medições e escape de HTML. 3 testes Python passaram, conferindo as fontes e os resultados exportados.

O navegador Chrome foi bloqueado pelo sandbox na inicialização (`setsockopt: Operation not permitted`). A conferência visual em navegador ficou pendente; os testes de DOM simulado não comprovam a apresentação visual. O CSS inclui layouts para celular e desktop, navegação por teclado e redução de movimento.
