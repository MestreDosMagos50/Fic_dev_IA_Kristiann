# Parecer Técnico e Análise de Calibração do Limiar

**Curso**: Formação em IA Generativa — UNEMAT / RISC  
**Módulo**: Bloco 04 — IA Generativa | **Aula 13**: Construindo um Assistente de Documentos  
**Etapa**: Parte 5 — Análise Técnica Fundamentada (Critério 6)

---

### Parágrafo de Análise e Justificativa Baseada em Medição (5 a 8 linhas)

Na bateria de auditoria executada sobre o acervo setorial, o assistente citou a página correta em **7 de 7 perguntas respondíveis (100% de acurácia de localização)** e operou a **recusa correta em 3 de 3 perguntas sem resposta no acervo (100% de conformidade)**. Para o acervo analisado, o limiar ótimo a ser adotado em produção é **0.45**: com ele, nenhuma pergunta legítima foi indevidamente recusada (**0 falsos negativos**, visto que a menor similaridade entre as respondíveis foi de **0.567**), ao mesmo tempo em que **66,7% das perguntas sem respaldo documental (similaridades 0.384 e 0.407) foram barradas diretamente na primeira barreira vetorial**, dispensando a chamada à LLM e zerando o custo de tokens dessas consultas. Manter o limiar em 0.25 sobrecarregaria a API enviando trechos irrelevantes para decisão do modelo, enquanto elevá-lo para 0.60 rejeitaria incorretamente consultas válidas (como a de valor estimado da contratação, com escore 0.567). Assim, o limiar de 0.45 equilibra a blindagem orçamentária contra alucinações e a integridade da recuperação factual.
