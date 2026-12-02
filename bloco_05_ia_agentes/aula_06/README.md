# Aula 06 — Introdução ao Agno

Solução do Mini LAB das páginas 60–62 do [material da aula](../../material/Aula06-20261116T175609Z-1-001/Aula06/Aula-06-Introducao-Agno.pdf), organizada no **bloco 05**, conforme a correção solicitada. O setor adotado é **compras e gestão documental**, seguindo o contexto dos exercícios anteriores.

A [interface guiada](mini_lab/painel.py) reúne as quatro partes do minilab: ferramentas, atendimento, verificações e revisão de minutas. Comece pela demonstração local, acompanhe a consulta ao protocolo e o cálculo do prazo e depois experimente o formulário. Os [12 arquivos originais](exemplos_referencia/) foram preservados.

**A demonstração funciona sem Agno e sem chave.** Ela executa as funções Python do exercício e usa sugestões de redação previamente preparadas. O modo OpenAI executa o agente com a chave da aula 02 e precisa das dependências completas e de rede.

- [Como executar o minilab](mini_lab/README.md).
- [Passo a passo da interface](mini_lab/LEIA-ME.txt).
- [Análise do material e dos exemplos](mini_lab/analise/README.md).
- [Resultado dos testes](mini_lab/resultados/testes.txt).
- [Diagnóstico do ambiente](mini_lab/resultados/diagnostico_ambiente.json).

Para abrir no seu terminal:

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_06/mini_lab
bash abrir_painel.sh
```

Abra **http://127.0.0.1:8506** e clique em **Começar exemplo guiado**. O script prepara somente as dependências da interface, se faltarem. Neste computador, elas já estão instaladas.

**Validação:** 38 testes passaram; um teste do guardrail real ficou pendente por falta do Agno. As seções e os percursos foram exercitados com `Streamlit AppTest`. O sandbox impediu abrir a porta do servidor e resolver os endereços do PyPI/OpenAI; não houve inspeção visual no navegador nem novas medições de modelos.

Os dados e o manual são fictícios. Os critérios de perguntas/minutas reais e de conferência humana dependem de exemplos do seu setor. A versão anterior no bloco 06 foi movida para esta pasta.
