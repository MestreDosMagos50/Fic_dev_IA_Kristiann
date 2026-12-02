# Parte 5 — Reflexão Crítica sobre o Experimento

Respostas elaboradas conforme as diretrizes do Mini LAB (três a cinco linhas por questão).

---

### 4. Qual prompt produziu o melhor documento, e qual produziu o melhor processo? Podem não ser o mesmo.
O **Prompt B** produziu o melhor documento final, pois entregou um ofício completo, polido e 100% pronto para assinatura, sem exigir nenhuma intervenção ou preenchimento adicional do servidor. Já o **Prompt C** produziu o melhor processo de engenharia, pois a abordagem de metaprompting permitiu identificar riscos de borda (como o perigo de projetar datas em dias úteis sem um calendário oficial) que um redator humano frequentemente esquece de explicitar na primeira tentativa.

---

### 5. Que restrição o Prompt C incluiu que você não havia pensado ao escrever o Prompt B?
O Prompt C incluiu a restrição de **não calcular nem fixar uma data de calendário para o término dos 15 dias úteis**. Como o modelo não possuía acesso ao calendário local de feriados municipais, estaduais ou eventuais pontos facultativos do órgão, qualquer tentativa da IA de deduzir o dia exato do vencimento do prazo constituiria uma alucinação perigosa para os prazos processuais da administração pública.

---

### 6. Que restrição do Prompt B se perdeu no Prompt C?
No Prompt C perdeu-se a **vedação absoluta ao uso de lacunas e campos entre colchetes**. Enquanto o Prompt B foi taxativo ao exigir a entrega de um documento inteiramente finalizado e pronto para emissão, o metaprompt gerado pela IA flexibilizou essa regra ao autorizar expressamente campos entre colchetes como `[Nome da Autoridade]` e `[Cargo]`, reintroduzindo esforço de retrabalho manual na rotina do órgão.

---

### 7. Se essa tarefa se repetir cinquenta vezes por mês, qual dos três você deixaria salvo, e por quê?
Para uma rotina de 50 execuções mensais, eu deixaria salvo o **Prompt B**, enriquecido pontualmente com a cláusula de não projeção de datas úteis aprendida no Prompt C. O Prompt B é ideal para compor um template parametrizável (recebendo nome, processo e prazo via variáveis), pois garante previsibilidade total de formato, zero esforço de revisão pós-geração e custos de inferência mais baixos por dispensar chamadas preliminares de metaprompt.
