# Aula 05 — Orquestração de Equipes no CrewAI

Implementação do Mini LAB das páginas 15–17 do [PDF da aula 05](../../material/Aula-05-Equipe-Agentes-CrewAI.docx.pdf), com análise dos oito arquivos originais do ZIP e interface local.

Abra a [prévia interativa](mini_lab/interface/index.html) ou execute o painel completo:

```bash
cd /home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_05_ia_agentes/aula_05/mini_lab
bash abrir_painel.sh
```

Depois abra **http://127.0.0.1:8765** e clique em **Começar o exemplo guiado**.
O pedido recomendado já vem preenchido, e a interface explica o atendimento
um passo de cada vez. A demonstração executa os três ramos no
CrewAI e salva os pareceres no SQLite sem chamar a API. A prévia HTML usa apenas
o navegador; a equipe de agentes é executada no modo OpenAI.

- [Análise do PDF e limites da validação](mini_lab/analise/analise_aula05.md).
- [Análise dos exemplos do ZIP e do desafio](mini_lab/analise/analise_exemplos_zip.md).
- [Guia da interface](mini_lab/interface/LEIA-ME.md).
- [Demonstração offline dos três ramos](mini_lab/resultados/demonstracao_offline/LEIA-ME.md).
- [Diagrama básico](mini_lab/diagramas/basico/basico.html).
- [Diagrama completo](mini_lab/diagramas/completo/completo.html).

**Desafio:** o classificador Python acertou os três casos com zero chamadas à API;
veja [a medição](mini_lab/resultados/desafio/regra.json). A comparação com modelo
e entre gerentes continua dependendo de rede: a OpenAI não resolveu por DNS
neste ambiente. O painel oferece as duas ações para executar no computador.

**Validação:** 31 verificações do Flow, do servidor e do percurso guiado JavaScript. A
inspeção visual no Chrome e a abertura do servidor ficaram limitadas pelo bloqueio
de sockets do sandbox; os testes do backend e do DOM mínimo passaram.

Os dados são **fictícios**. A simulação anterior permanece identificada. No novo
painel Python, o caso restritivo pausa para seu parecer. A implementação não
envia respostas a cidadãos. Os originais estão em [exemplos_referencia](exemplos_referencia/).
