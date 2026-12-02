# Aula 07 — Agentes com memória persistente

Material analisado: DOCX, 74 slides e exemplos de `material/aula07-20261117T175040Z-1-001/aula07`. O minilab está nos slides **69–72**.

A [solução](mini_lab/README.md) adapta o exercício a **compras e gestão documental**: roteiro de 14 turnos, 8 verificações, comparação de memória, inspeção e eliminação, vazamento e ficha de decisões. Inclui o desafio de expurgo após 30 dias de inatividade.

**Interface explicativa disponível:** [abrir o protótipo](mini_lab/interface/index.html), com resultados, conversa por turno, privacidade e os exemplos 01 a 04 comentados. Para atualizar os dados e abrir no navegador:

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_07/mini_lab
bash abrir_interface.sh
```

**Há uma execução OpenAI completa**, salva em `20261117T183040972677Z_openai`: A acertou 0/8; B, 8/8; C, 3/8; D, 7/8; E, 2/8. A primeira tentativa havia falhado por conexão. A interface distingue as medições dessa rodada das simulações locais. Os custos usam as tarifas didáticas do material.

**Validação:** 17 testes do minilab e 12 da interface/exportação passaram. O sandbox bloqueou a inicialização do Chrome; a interface teve verificações de lógica e navegação com DOM simulado, sem conferência visual no navegador.

- [Como executar](mini_lab/README.md).
- [Como explorar a interface](mini_lab/interface/README.md).
- [Análise do material e ficha de decisões](mini_lab/analise/ANALISE.txt).
- [Última execução local](mini_lab/resultados/ULTIMA_EXECUCAO.txt).
- [Resultado dos testes](mini_lab/resultados/testes.txt).
- [Exemplos originais preservados](exemplos_referencia/PROVENIENCIA.json).

Os exemplos fornecem a base, mas não resolvem integralmente o minilab: faltam o roteiro próprio do setor, a ficha de decisões, o expurgo e uma contagem verificável das chamadas auxiliares.
