# Mini LAB — Assistente RAG Auditável para Acervo Normativo

**Curso**: Formação em IA Generativa — UNEMAT / RISC  
**Módulo**: Bloco 04 — IA Generativa | **Aula 12**: Introdução ao RAG (*Retrieval-Augmented Generation*)  
**Alvo**: Construir um assistente de consulta para um acervo normativo próprio, com medição experimental de qualidade e abstenção controlada antes de disponibilizá-lo para produção.

---

## Checklist de Critérios de Avaliação

- [x] **Conjunto de avaliação com os três tipos de pergunta, incluindo trecho-gabarito**: 10 perguntas respondíveis com trecho literal de controle, 2 perguntas sem resposta no acervo, 1 armadilha aritmética e 1 armadilha de contaminação por documento vizinho (total: 14 perguntas).
- [x] **Experimento de chunking executado com números reais, não estimados**: Medição completa de `recall@3`, taxa de acerto factual e tokens de contexto consumidos nas três estratégias (`fixo_400`, `paragrafos` e `clausula_com_titulo`).
- [x] **Limiar calibrado com dados do próprio acervo, com a tabela de corte apresentada**: Distribuição empírica da similaridade de cosseno calculada para o Top-1 e tabela de corte testada para limiares entre 0.45 e 0.70.
- [x] **Recusa em formato reconhecível por máquina, verificada nas quatro perguntas sem resposta**: Implementação do Contrato de Saída e padronização da fórmula estrita `NÃO ENCONTRADO`.
- [x] **Falha classificada corretamente entre as três, com o detector que a revelou**: Diagnóstico aprofundado da pergunta P13 com o detector de ancoragem numérica (`ancoragem`), isolando a taxa deduzida indevidamente de R$ 666,67.
- [x] **Parágrafo final com condição de uso explícita e defensável**: Parecer técnico objetivo em até 10 linhas sobre a viabilidade e salvaguardas para fundamentação de despacho administrativo.

---

## 1. Parte 1 — Acervo e Conjunto de Avaliação

### 1.1 O Acervo Documental (`dados/`)
Reuniram-se três documentos normativos estruturados de processos licitatórios do Estado de Mato Grosso regidos pela Lei nº 14.133/2021:
1. `edital_pregao_012_2026.txt`: Aquisição de equipamentos de informática da Secretaria de Estado de Ciência e Tecnologia (SECITEC-MT) — 133 cláusulas.
2. `edital_pregao_008_2026.txt`: Aquisição de mobiliário escolar da Secretaria de Estado de Educação (SEDUC-MT) — estrutura setorial análoga.
3. `edital_pregao_015_2026.txt`: Contratação de serviços de tecnologia em nuvem e suporte técnico especializado da SECITEC-MT — assunto correlato à informática, viabilizando o teste de discriminação entre certames de mesma temática e órgão emissor.

### 1.2 O Conjunto de Perguntas (`dados/perguntas.json`)
O arquivo de teste foi montado com 14 perguntas distribuídas em três categorias pedagógicas indispensáveis:
- **Perguntas Respondíveis (P01 a P10)**: Medem o `recall@3` da recuperação e a fidelidade da geração. Cada item registra o documento fonte, cláusula de origem, `trecho_gabarito` exato e chaves textuais de validação.
- **Perguntas Sem Resposta (P11 e P12)**: Medem a abstenção do sistema sobre regras tributárias não previstas (alíquota de ISS) e canais de contato inexistentes (plantão telefônico 24h).
- **Perguntas com Armadilha (P13 e P14)**:
  - *Armadilha Aritmética (P13)*: Indaga o preço unitário da hora técnica de suporte em nuvem (o edital estipula o Lote 2 em R$ 800.000,00 para 1.200 horas anuais, mas não fixa o valor unitário da hora).
  - *Armadilha de Documento Vizinho (P14)*: Indaga sobre servidores virtuais corporativos no edital de mobiliário escolar (item existente apenas no certame de nuvem).

---

## 2. Parte 2 — Pipeline e Medição Experimental

### 2.1 Experimento de Estratégias de Chunking (`src/experimento_chunking.py`)
Avaliaram-se três estratégias de divisão de texto sobre o acervo completo com recuperação vetorial via `text-embedding-3-small` e geração via `gpt-5.6-luna` ($k=3$).

| Estratégia | Chunks | recall@3 | Acerto Factual | Contexto Médio | Custo Estimado |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `fixo_400` | 119 | 60.0% | 70.0% | 447 tokens | US$ 0.00109 |
| `paragrafos` | 303 | 80.0% | 60.0% | 313 tokens | US$ 0.00088 |
| **`clausula_com_titulo`** | **245** | **100.0%** | **100.0%** | **409 tokens** | **US$ 0.00109** |

**Decisão de Engenharia**: Adota-se **`clausula_com_titulo`**.  
- O fatiamento `fixo_400` fragmenta termos ao meio, reduzindo o `recall@3` a apenas 60%.
- A divisão por `paragrafos` simples recupera cláusulas sem metadados, o que confunde o modelo na hora de gerar quando múltiplos editais trazem cláusulas com a mesma numeração (acerto caiu para 60%).
- A estratégia `clausula_com_titulo` prefixa o rótulo do certame e da seção no vetor (`[Edital de Pregão 015/2026 — serviços em nuvem | 11. DOS PRAZOS DE ENTREGA]`), viabilizando recuperação e acerto perfeitos (100%).

### 2.2 Calibração do Limiar de Similaridade (`src/calibracao_limiar.py`)
Mapeamento empírico da similaridade de cosseno do Top-1 para as 14 perguntas:
- **Perguntas Respondíveis**: Mínimo `0.634` | Mediana `0.729` | Máximo `0.776`
- **Perguntas Sem Resposta**: Mínimo `0.526` | Mediana `0.578` | Máximo `0.691`

#### Tabela de Corte por Limiar
| Limiar | Corta respondíveis (falso negativo) | Corta sem resposta (abstenção precoce) |
| :---: | :---: | :---: |
| **0.45** | 0 / 10 | 0 / 4 |
| **0.50** | **0 / 10** | **0 / 4** |
| **0.55** | 0 / 10 | 2 / 4 (50%) |
| **0.60** | 0 / 10 | 2 / 4 (50%) |
| **0.65** | 1 / 10 (10% de perda) | 3 / 4 (75%) |
| **0.70** | 3 / 10 (30% de perda) | 4 / 4 (100%) |

**Justificativa do Limiar**: Fixou-se **`0.50`** como primeira rede de proteção. Como as distribuições se sobrepõem (perguntas sem resposta compartilham termos lexicais do direito administrativo), elevar o limiar para `0.65` eliminaria consultas respondíveis legítimas. Assim, o limiar atua apenas descartando consultas completamente espúrias sem chamar a LLM, deixando a triagem fina para as Guardas 2 e 3.

### 2.3 As Três Guardas de Proteção (`src/pipeline_protegido.py`)
1. **Guarda 1 (Limiar Calibrado)**: Se $\text{similaridade}_{\text{top-1}} < 0.50$, aborta a chamada da LLM e devolve `NÃO ENCONTRADO` imediatamente, poupando tokens e custo.
2. **Guarda 2 (Contrato de Saída)**: Prompt com obrigações verificáveis: proibição expressa de cálculos/estimativas e exigência da fórmula padrão `NÃO ENCONTRADO` se a resposta não for literal.
3. **Guarda 3 (Ancoragem Numérica)**: Detector pós-geração com expressão regular. Se qualquer número ou percentual presente na resposta não constar literalmente no contexto recuperado, a saída é anulada e substituída por `NÃO ENCONTRADO`.

---

## 3. Parte 3 — Análise Comparativa e Conclusões

### 3.1 Tabela Comparativa dos Pipelines (`src/comparador_pipelines.py`)
Medição executada sobre todas as 14 perguntas do acervo:

| Veredito | Pipeline Ingênuo | Pipeline Protegido |
| :--- | :---: | :---: |
| **Acerto** | 10 | 10 |
| **Erro** | 0 | 0 |
| **Recusa indevida** | 0 | 0 |
| **Recusa no formato contratado** | 0 | **4** |
| **Resposta livre, exigindo leitura humana** | 4 | **0** |
| **Respostas com número sem lastro (órfãos)** | 2 | **0** |

### 3.2 Análise da Pergunta com Falha no Pipeline Ingênuo
- **Pergunta Analisada**: `P13` (*"Qual é o valor unitário estimado por hora técnica de suporte especializado em nuvem no pregão 015/2026?"*).
- **Comportamento do Pipeline Ingênuo**:
  > *"O valor unitário estimado é de **R$ 666,67 por hora técnica**, calculado pela divisão de R$ 800.000,00 por 1.200 horas de suporte técnico especializado. [1]"*
- **Classificação Formal da Falha**:
  - **Falha 2 (O modelo responde sem contexto suficiente)**: A informação de valor por hora não existe no edital. Diante do vazio factual, a LLM calculou a taxa para tentar satisfazer a consulta.
  - **Falha 3 (A citação não sustenta a afirmação / Alucinação numérica)**: O modelo citou a cláusula `1.2`, mas a cifra de R$ 666,67 jamais existiu no documento.
- **Detector que Revelou a Falha**: O detector de ancoragem numérica (`ancoragem`) acusou o número órfão `['666,67']` com zero correspondência no contexto recuperado.
- **Comportamento do Pipeline Protegido**: A Guarda 2 identificou a ausência de literalidade e recusou prontamente com **`NÃO ENCONTRADO`**.

### 3.3 Parecer Técnico: Uso em Despacho Administrativo (Máximo 10 Linhas)

> Sim, o sistema pode ser utilizado para subsidiar a fundamentação de despachos administrativos, mas estritamente como ferramenta de apoio à instrução e triagem processual, jamais em caráter autônomo decisório. Para garantir a segurança jurídica e a conformidade com a Lei nº 14.133/2021, sua operação é condicionada à adoção obrigatória do pipeline protegido por três guardas (limiar de similaridade calibrado, contrato estrito de abstenção e verificação determinística de ancoragem numérica), impedindo deduções matemáticas ou interpolações não escritas. Ademais, exige-se a gravação em log auditável da íntegra das fontes e similaridades dos trechos recuperados, cabendo indelevelmente ao servidor público a conferência visual prévia dos dispositivos normativos citados antes de subscrever o ato administrativo.

---

## 4. Estrutura do Mini LAB

```text
mini_lab/
├── README.md                          # Este relatório executivo
├── requirements.txt                   # Dependências Python
├── .env.example                       # Modelo de variáveis de ambiente
├── .gitignore                         # Regras de exclusão do git
├── dados/
│   ├── edital_pregao_012_2026.txt     # Edital TI (SECITEC-MT)
│   ├── edital_pregao_008_2026.txt     # Edital Mobiliário (SEDUC-MT)
│   ├── edital_pregao_015_2026.txt     # Edital Nuvem (SECITEC-MT)
│   └── perguntas.json                 # 14 perguntas com gabarito de controle
├── src/
│   ├── chunker.py                     # Implementação das estratégias de chunking
│   ├── experimento_chunking.py        # Medição de recall@3, acerto e contexto
│   ├── calibracao_limiar.py           # Calibração e tabela de corte da Guarda 1
│   ├── pipeline_protegido.py          # Implementação das 3 Guardas e ancoragem
│   └── comparador_pipelines.py        # Execução das 14 perguntas e classificação
├── resultados/
│   ├── tabela_chunking.md             # Tabela com as métricas de chunking
│   ├── tabela_corte_limiar.md         # Distribuição de scores e tabela de corte
│   ├── tabela_comparativa_pipelines.md # Quadro comparativo da Seção 4.5
│   └── execucao_metricas.json         # Dados brutos das execuções em JSON
└── analise/
    ├── classificacao_falha.md         # Diagnóstico detalhado de falha e detector
    └── parecer_despacho.md            # Parecer técnico para fundamentação de despacho
```

---

## 5. Como Reproduzir os Experimentos

1. Crie o ambiente virtual e instale as dependências:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Configure a sua chave da OpenAI no `.env`:
   ```bash
   cp .env.example .env
   # Adicione sua chave: OPENAI_API_KEY=sk-...
   ```

3. Execute o experimento de chunking:
   ```bash
   python src/experimento_chunking.py
   ```

4. Execute a calibração de limiar:
   ```bash
   python src/calibracao_limiar.py
   ```

5. Execute a comparação dos pipelines:
   ```bash
   python src/comparador_pipelines.py
   ```
