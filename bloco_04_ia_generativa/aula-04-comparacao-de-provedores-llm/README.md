# Aula 04 — Comparação de Provedores de LLM: Latência, Custo e Qualidade

Bem-vindo à **Aula 04 do Bloco 04 (IA Generativa)** do curso FIC DEV IA.

Nesta aula, exploramos a engenharia de infraestrutura e avaliação comparativa de modelos de linguagem de grande porte (LLMs), investigando o ecossistema de inferência dividido entre **contratação direta de provedores especializados** (como Groq e OpenAI) e **roteadores inteligentes de inferência** (como o Inference Router da Hugging Face).

---

## Objetivos de Aprendizagem

1. **Aferição Sistemática de Desempenho:** Medir empíricamente a latência real de tempo de resposta por chamada (`time.perf_counter()`).
2. **Contabilidade de Tokens e Custos:** Extrair contadores de tokens (`prompt_tokens` e `completion_tokens`) de `response.usage` e calcular custos em dólares (`US$/chamada`) com tabelas tarifárias dinâmicas.
3. **Resiliência e Engenharia de Exceções:** Implementar tratamento com blocos `try/except` de granularidade fina para tolerar falhas de cota (ex: HTTP 402), erros de autenticação (HTTP 401) e timeouts de rede sem quebrar o pipeline.
4. **Arquitetura de Roteamento Mono-Configuração:** Desenvolver código agnóstico ao provedor, capaz de alternar backends por meio de uma única variável declarativa ou argumento de linha de comando.
5. **Avaliação Crítica de Fatos e Conformidade Pública:** Identificar alucinações e omissões factuais sutis em respostas sobre legislação brasileira (Lei 14.133/2021) e ponderar os impactos da LGPD na escolha entre roteadores e contratação direta.

---

## Conteúdo da Aula

### 1. Exemplos Práticos (`exemplos/`)
- [`exemplo01_chamada_groq.py`](file:///home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/exemplos/exemplo01_chamada_groq.py): Conexão direta com a infraestrutura de LPUs da Groq (`https://api.groq.com/openai/v1`).
- [`exemplo02_chamada_roteador_hf.py`](file:///home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/exemplos/exemplo02_chamada_roteador_hf.py): Chamada via roteador da Hugging Face usando sufixos de roteamento (`:cheapest`, `:fastest`).
- [`exemplo03.py`](file:///home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/exemplos/exemplo03.py): O padrão canônico de destino definido por variável única (`DESTINO = ...`).
- [`exemplo04.py`](file:///home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/exemplos/exemplo04.py): Descoberta em tempo real do catálogo de provedores de inferência que servem o modelo selecionado (exibindo preços e status).

### 2. Mini LAB (`mini_lab/`)
- **Parte 1 (Preparação):** Configuração de chaves no `.env`, salvaguardas no `.gitignore` e virtualenv isolado com dependências (`openai`, `python-dotenv`, `requests`).
- **Parte 2 (Desenvolvimento):** Execução do script [`comparador_provedores.py`](file:///home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/mini_lab/src/comparador_provedores.py) com registro de dados em [`resultados_execucao.txt`](file:///home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/mini_lab/resultados/resultados_execucao.txt).
- **Parte 3 (Análise):** Quadro comparativo estruturado em [`quadro_comparativo.md`](file:///home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/mini_lab/analise/quadro_comparativo.md) e síntese conclusiva em [`conclusao.md`](file:///home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/mini_lab/analise/conclusao.md).
- **Parte 4 (Desafio Opcional):** Script reescrito em [`comparador_configuravel.py`](file:///home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/mini_lab/desafio_opcional/comparador_configuravel.py) e parecer técnico-jurídico em [`analise_contratacao_direta_vs_roteador.md`](file:///home/ficdevia-16-tarde/projetos/Fic_dev_IA_Kristiann/bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/mini_lab/desafio_opcional/analise_contratacao_direta_vs_roteador.md).

---

## Como Rodar os Testes

```bash
cd bloco_04_ia_generativa/aula-04-comparacao-de-provedores-llm/mini_lab
source .venv/bin/activate

# Executa o comparador completo (Parte 2)
python src/comparador_provedores.py

# Executa o desafio opcional (Parte 4)
python desafio_opcional/comparador_configuravel.py --destino hf_cheapest
```
