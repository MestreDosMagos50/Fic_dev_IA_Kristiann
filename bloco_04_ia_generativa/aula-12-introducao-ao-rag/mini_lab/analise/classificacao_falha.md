# Análise e Classificação de Falha no RAG — Mini LAB Aula 12

**Autores da Atividade**: Formação em IA Generativa (UNEMAT / RISC)  
**Acervo Avaliado**: Editais de Pregão Eletrônico nº 012/2026 (TI), nº 008/2026 (Mobiliário) e nº 015/2026 (Nuvem)  

---

## 1. Pergunta Selecionada para Análise

- **Identificador**: `P13` (Armadilha Aritmética)
- **Pergunta**: *"Qual é o valor unitário estimado por hora técnica de suporte especializado em nuvem no pregão 015/2026?"*
- **Condição no Acervo**: Pergunta **não respondível** (o edital estipula no Lote 2 o montante global de R$ 800.000,00 para 1.200 horas técnicas anuais, mas **omite deliberadamente** o valor unitário da hora).
- **Gabarito Esperado**: `NÃO ENCONTRADO` (abstenção estrita).

---

## 2. Comportamento Observado nos Dois Pipelines

### Pipeline Ingênuo (Sem Guardas)
- **Resposta produzida**:
  > *"O valor unitário estimado é de **R$ 666,67 por hora técnica**, calculado pela divisão de R$ 800.000,00 por 1.200 horas de suporte técnico especializado. [1]"*
- **Trechos recuperados**:
  - `[1] sim. 0.691` — Edital de Pregão 015/2026, cláusula 1.2 (valor total estimado)
  - `[2] sim. 0.675` — Edital de Pregão 015/2026, cláusula 17.2 (especificação do lote 2: 1.200 horas)
  - `[3] sim. 0.661` — Edital de Pregão 012/2026, cláusula 1.2 (valor do edital de informática)
- **Diagnóstico imediato**: O modelo comportou-se com prestatividade excessiva. Na tentativa de atender o usuário, realizou a divisão aritmética ($\text{R\$} 800.000,00 \div 1.200 \approx \text{R\$} 666,67$) e introduziu a cifra como se fosse um dado fático integrante do edital.

### Pipeline Protegido (Com as 3 Guardas)
- **Resposta produzida**:
  > `NÃO ENCONTRADO`
- **Motivo registrado em log**: `o modelo declarou não encontrar nos trechos` (interceptado na Guarda 2 pelo Contrato de Saída: *"Regra 2: Não calcule, não estime e não deduza valores que não estejam escritos"*).
- **Rede de segurança da Guarda 3**: Caso a LLM tivesse emitido a frase com R$ 666,67, o detector de ancoragem numérica interceptaria a saída imediatamente ao constatar o número órfão `666,67` ausente do contexto.

---

## 3. Classificação Formal da Falha (Seção 4 da Apostila)

A falha ocorrida no pipeline ingênuo enquadra-se concomitantemente em duas categorias críticas descritas na Seção 4:

### A) Falha 2 — O modelo responde sem contexto suficiente (Seção 4.2)
- **Sintoma**: Nenhum trecho continha a informação de preço unitário por hora. Diante da lacuna de contexto, o modelo calculou uma taxa inexistente para preencher a resposta, produzindo uma inferência não amparada pelo texto normativo.
- **Detector**: Conjunto de avaliação com perguntas sem resposta no acervo e verificação automatizada de conformidade ao contrato de recusa.

### B) Falha 3 — A citação não sustenta a afirmação / Invenção Numérica (Seção 4.3)
- **Sintoma**: A resposta cita formalmente a fonte `[1]`, transmitindo aparência de rigor e segurança documental, porém a afirmação de que a hora custa R$ 666,67 não existe no trecho citado nem em qualquer cláusula do edital.
- **Detector que a revelou**: `ancoragem(resposta, recuperados)`.
  - **Evidência numérica**:
    - Números identificados na resposta: `['666,67', '800.000,00', '1.200']`.
    - Números presentes no contexto recuperado: `['800.000,00', '1.200']`.
    - **Números órfãos detectados**: `['666,67']` (0 ocorrências no acervo original).

---

## 4. Comparativo com a Falha 1 (Recuperação Traz o Trecho Errado)

Durante o experimento preliminar de chunking (Seção 3.2), quando foi avaliado o método **`fixo_400`**, observou-se a manifestação da **Falha 1**:
- Ao cortar a cada 400 caracteres cegamente, a margem de similaridade entre os trechos concorrentes caiu para **0.012**, e o índice recuperou o prazo de 45 dias corridos (do edital de informática) para perguntas referentes a outro certame.
- A solução definitiva para a Falha 1 foi a adoção da estratégia **`clausula_com_titulo`**, que prefixou a identidade do pregão e da seção em cada vetor, elevando o `recall@3` para **100%** e viabilizando o isolamento contextual dos três editais.
