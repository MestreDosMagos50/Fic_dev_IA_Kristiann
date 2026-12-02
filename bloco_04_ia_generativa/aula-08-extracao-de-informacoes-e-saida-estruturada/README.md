# Aula 08 — Extração de Informações e Saída Estruturada

Bem-vindo à **Aula 08 do Bloco 04 (IA Generativa)** do curso FIC DEV IA, ministrada pelos Professores **Dr. Benevid Felix da Silva** e **Dr. Robson Gomes de Melo**.

Nesta aula, investigamos a transição fundamental do processamento de texto livre para o paradigma de **Contratos de Dados Formais**, explorando **Structured Outputs com validação via Pydantic**, a nova família de modelos **GPT-5.6 Luna**, as mudanças operacionais nas chamadas de API de raciocínio e a integração com **regras de negócio na administração pública**.

---

## 1. O Problema no Serviço Público

O setor de prestação de contas da Secretaria de Educação e dos demais órgãos estaduais recebe mensalmente centenas de notas fiscais, comprovantes, termos de empenho e requerimentos administrativos de servidores. Historicamente, servidores públicos despendem milhares de horas em digitação manual de campos em planilhas e sistemas ERP para conferência contábil, um processo lento, oneroso e sujeito a erros de transcrição que frequentemente só são descobertos em auditorias dos Tribunais de Contas.

A tentativa inicial de automação (comum em 2024) consistia em instruir o LLM em linguagem natural: *"responda apenas em JSON"*. Essa abordagem revelou-se frágil em produção:
* O modelo envolvia o JSON em blocos markdown (` ```json ... ``` `) ou textos introdutórios;
* Nomes de chaves variavam a cada execução (`num_nf`, `numero`, `nota_numero`);
* Valores numéricos vinham mascarados como texto (`"R$ 1.500,00"`) ou booleanos como strings;
* O código de integração acabava inflado com centenas de linhas de tratamento de exceção (`KeyError`, `ValueError`, `json.JSONDecodeError`).

Com a chegada dos **Structured Outputs** nativos nas APIs modernas, o modelo passa a ter a sua geração restringida token a token por um **JSON Schema restrito gerado a partir de uma classe Pydantic**. A garantia de conformidade de tipos e estrutura passa do prompt para a própria infraestrutura da API.

---

## 2. As Quatro Abordagens de Saída Estruturada

| Abordagem | O que faz | Garantia Formal | Limitações na Prática |
| :--- | :--- | :---: | :--- |
| **Instrução no Prompt** | Pede formato em linguagem natural no texto | **Nenhuma** | Taxa de falha de 5% a 10% em lotes grandes; texto explicativo misturado; chaves imprevisíveis. |
| **JSON Mode** | Obriga a sintaxe a ser um objeto JSON válido | **Sintaxe** | Chaves e estrutura continuam livres para o modelo escolher, omitir ou renomear. |
| **Chamada de Função (Tools)** | Descreve parâmetros tipados de uma ação | **Sintaxe e Tipos** | Projetada para disparar operações no sistema, com restrições de raciocínio no endpoint clássico. |
| **Structured Outputs** | Restringe a geração a um JSON Schema estrito | **Sintaxe, Tipos e Estrutura** | Objeto 100% tipado devolvido diretamente em Python com autocompletar e validação imediata. |

---

## 3. O Modelo desta Aula: GPT-5.6 Luna

A família GPT-5.6 opera com janela de contexto de 1,05 milhão de tokens e subdivide-se em três perfis:

* **gpt-5.6-sol:** Topo de linha para raciocínio analítico longo e tarefas agênticas complexas;
* **gpt-5.6-terra:** Equilíbrio ótimo entre capacidade analítica e custo de processamento;
* **gpt-5.6-luna:** Nível de altíssima velocidade e menor custo por token, ideal para rotinas de extração estruturada.

### Tabela de Preços Praticada (por 1 milhão de tokens):

| Modelo | Entrada (Contexto Curto) | Saída (Contexto Curto) | Entrada (Contexto Longo) | Saída (Contexto Longo) |
| :--- | :---: | :---: | :---: | :---: |
| **gpt-5.6-sol** | US$ 4,00 | US$ 20,00 | US$ 8,00 | US$ 30,00 |
| **gpt-5.6-terra** | US$ 2,00 | US$ 12,00 | US$ 4,00 | US$ 18,00 |
| **gpt-5.6-luna** | **US$ 0,20** | **US$ 1,20** | **US$ 0,40** | **US$ 1,80** |

> **Nota:** Extração de campos pré-existentes em documentos administrativos é uma tarefa predominantemente de **leitura e mapeamento**, e não de cálculo matemático profundo. Portanto, o **GPT-5.6 Luna** oferece a melhor relação custo-benefício, reduzindo os custos operacionais em até 20 vezes em comparação aos níveis superiores.

---

## 4. O que Mudou na Chamada da API

Os modelos recentes de raciocínio introduziram regras estritas que devolvem HTTP 400 se parâmetros herdados forem utilizados:

1. **`max_tokens` foi substituído por `max_completion_tokens`:** O novo nome reflete que o teto orçamentário engloba tanto os tokens da resposta visível quanto os tokens de raciocínio interno.
2. **`temperature` e `top_p` não são mais ajustáveis:** Para modelos de raciocínio, a amostragem determinística é garantida pelo esquema formal e não por manipulação de hiperparâmetros. Enviar `temperature=0` ou `top_p` gera recusa imediata da API.
3. **`reasoning_effort` controla o esforço cognitivo:** Aceita `none`, `low`, `medium`, `high` e `xhigh`. Em tarefas puras de extração, `none` ou `low` são ideais pois economizam tokens e evitam latência desnecessária.
4. **A Armadilha da Resposta Vazia:** Se `reasoning_effort` for elevado e o `max_completion_tokens` for restrito, o modelo esgota todo o orçamento no raciocínio interno, devolvendo conteúdo vazio (`""`) com `finish_reason == "length"`. É mandatório verificar `if escolha.finish_reason != "stop": raise RuntimeError(...)`.

---

## 5. Estrutura da Pasta da Aula

```text
aula-08-extracao-de-informacoes-e-saida-estruturada/
├── README.md                                       # Guia completo da aula e conceitos teóricos
├── arquivos/aula08/                                # Apostila oficial e documentos de apoio
│   └── Aula-08-Extracao-Saida-Estruturada.docx.pdf # Documento original do curso
├── exemplos/                                       # Scripts didáticos demonstrativos
│   ├── exemplo01.py                                # Parâmetros recusados, reasoning_effort e resposta vazia
│   ├── exemplo02.py                                # JSON Mode e instabilidade de chaves
│   ├── exemplo03.py                                # Structured Outputs com Pydantic (.parse())
│   ├── exemplo04.py                                # Responses API vs Chat Completions e Function Calling
│   └── exemplo05.py                                # Validação de Regras de Negócio e isolamento de falhas
└── mini_lab/                                       # Laboratório prático da aula
    ├── .env.example                                # Modelo de variáveis de ambiente
    ├── .env                                        # Credenciais locais
    ├── .gitignore                                  # Proteção contra vazamento de credenciais
    ├── requirements.txt                            # Dependências Python (openai, pydantic, python-dotenv)
    ├── README.md                                   # Documentação e resolução detalhada do Mini LAB
    ├── documentos/                                 # Documentos administrativos de teste
    │   ├── empenho_01_valido.txt                   # Nota de empenho 100% regular
    │   ├── empenho_02_erro_calculo.txt             # Nota com divergência aritmética de itens
    │   └── empenho_03_cnpj_invalido_data.txt       # Nota com CNPJ inválido e data irregular
    ├── src/                                        # Códigos executáveis do laboratório
    │   ├── esquema.py                              # Esquema Pydantic (Camada 1: Estrutural)
    │   ├── validadores.py                          # Funções de conferência de regras de negócio (Camada 2)
    │   ├── extrator_conferente.py                  # Script da Parte 3 (Extração em lote com isolamento)
    │   ├── medicao_reasoning.py                    # Script da Parte 4 (Medição none vs high)
    │   └── test_extrator.py                        # Suite de testes automatizados
    ├── resultados/                                 # Artefatos produzidos pela execução
    │   ├── resultado_extracao.json                 # JSON consolidado da extração e auditoria
    │   └── quadro_medicao.md                       # Tabela de medição preenchida com conclusão
    └── analise/                                    # Pareceres conceituais
        └── conclusao_medicao.md                    # Análise aprofundada de custos e governança
```

---

## 6. Validação em Duas Camadas: Forma vs. Verdade

Um dos conceitos centrais desta aula é a distinção clara entre as duas camadas de validação:

```
┌────────────────────────────────────────────────────────────────┐
│ CAMADA 1: Validação Estrutural (Resolvida pelo Modelo / API)   │
│ Garantida via Structured Outputs + Pydantic:                   │
│ - Presença de todos os campos obrigatórios                     │
│ - Tipos estritos (str, int, float, list, Literal)              │
│ - Ausência de texto espúrio fora do JSON                       │
└───────────────────────────────┬────────────────────────────────┘
                                │
                                ▼
┌────────────────────────────────────────────────────────────────┐
│ CAMADA 2: Validação de Negócio (Resolvida pelo Código Python)  │
│ Regras do Domínio da Administração Pública:                    │
│ - Dígitos verificadores do CNPJ/CPF (Módulo 11)                │
│ - Formato cronológico e temporalidade da data                  │
│ - Aritmética contábil: Soma dos Itens == Valor Total Declarado │
│ - Limites legais da Lei nº 14.133/2021 (ex: compras diretas)  │
└────────────────────────────────────────────────────────────────┘
```
