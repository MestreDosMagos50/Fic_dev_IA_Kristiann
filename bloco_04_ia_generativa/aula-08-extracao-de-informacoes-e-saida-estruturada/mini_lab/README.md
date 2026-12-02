# Mini LAB — Extrator de Documentos Administrativos com Esquema Garantido e Conferência de Regras de Negócio

> **Módulo:** Bloco 04 — Inteligência Artificial Generativa  
> **Aula 08:** Extração de Informações e Saída Estruturada  
> **Autores:** Prof. Dr. Benevid Felix da Silva, Prof. Dr. Robson Gomes de Melo  
> **Tema:** Automação Contábil e Fiscal na Administração Pública com GPT-5.6 Luna e Pydantic

---

## 1. Visão Geral do Projeto

Este laboratório constrói o protótipo do **Extrator de Documentos Administrativos** para o setor de prestação de contas da Secretaria de Estado de Educação (SEDUC-MT). O sistema automatiza a leitura, extração, tipagem e conferência contábil de **Notas de Empenho Orçamentário**, superando a fragilidade das abordagens legadas de 2024 (que dependiam de prompts em linguagem natural ou do JSON Mode sem garantia formal de chaves).

### O Sistema Implementa:
1. **Contrato Formal de Dados (Camada 1):** Esquema Pydantic estrito (`NotaEmpenho` e `ItemEmpenho`) com campos `Literal`, `Optional` e lista de subobjetos;
2. **Extração com Structured Outputs:** Utilização do método nativo `client.chat.completions.parse` no modelo `gpt-5.6-luna`;
3. **Salvaguardas de Raciocínio e Segurança:** Verificação obrigatória de `message.refusal` e de `finish_reason == "stop"` para blindagem contra a armadilha da resposta vazia;
4. **Validação de Regras de Negócio (Camada 2):** Quatro regras de auditoria contábil e jurídica em código Python (Módulo 11 da Receita Federal para CNPJ, temporalidade cronológica DD/MM/AAAA, fechamento aritmético de itens e teto legal de compras diretas da Lei nº 14.133/2021);
5. **Tolerância a Falhas em Lote:** Tratamento de erro com isolamento estrito por documento, garantindo que inconsistências pontuais jamais interrompam o lote;
6. **Medição de Desempenho e Raciocínio:** Benchmarking comparativo de consumo de tokens e latência variando `reasoning_effort` entre `none` e `high`.

---

## 2. Estrutura de Arquivos do Mini LAB

```text
mini_lab/
├── .env.example                                # Exemplo de configuração de credenciais
├── .env                                        # Credenciais locais (OPENAI_API_KEY)
├── .gitignore                                  # Proteção contra versionamento de chaves
├── requirements.txt                            # Dependências Python (openai, pydantic, python-dotenv, pytest)
├── README.md                                   # Guia completo de execução e documentação técnica
├── documentos/                                 # Documentos administrativos de teste
│   ├── empenho_01_valido.txt                   # Empenho 2026NE00142: Regular (0 alertas - APROVADO)
│   ├── empenho_02_erro_calculo.txt             # Empenho 2026NE00189: Divergência aritmética (RETIDO)
│   └── empenho_03_cnpj_invalido_data.txt       # Empenho 2026NE00205: CNPJ e data irregulares (RETIDO)
├── src/                                        # Códigos-fonte da solução
│   ├── esquema.py                              # Parte 2: Esquema Pydantic (Camada Estrutural)
│   ├── validadores.py                          # Camada de Regras de Negócio (Módulo 11, data, aritmética)
│   ├── extrator_conferente.py                  # Parte 3: Pipeline de extração e auditoria em lote
│   ├── medicao_reasoning.py                    # Parte 4: Medição empírica de reasoning_effort
│   └── test_extrator.py                        # Suite de testes automatizados unitários e de integração
├── resultados/                                 # Arquivos gerados pelas execuções
│   ├── resultado_extracao.json                 # JSON consolidado da auditoria dos 3 documentos
│   └── quadro_medicao.md                       # Tabela de medição empírica e conclusão
└── analise/                                    # Pareceres técnicos aprofundados
    ├── conclusao_medicao.md                    # Análise de custos, tokens e raciocínio profundo
    └── parecer_governanca_extracao.md          # Diretrizes de LGPD e segurança contábil
```

---

## 3. Resolução Passo a Passo do Mini LAB

### Parte 1 — Preparação do Ambiente

1. **Instalar dependências Python:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Configurar as variáveis de ambiente:**
   ```bash
   cp .env.example .env
   # Adicione sua chave em OPENAI_API_KEY=se_disponivel
   ```
3. **Execução e Observação dos Exemplos da Aula:**
   * `python ../exemplos/exemplo01.py`: Demonstra a recusa imediata de `max_tokens`, `temperature` e `top_p` no `gpt-5.6-luna`, e ilustra como o raciocínio profundo em orçamentos curtos provoca respostas vazias com `finish_reason == "length"`.
   * `python ../exemplos/exemplo02.py`: Demonstra que o JSON Mode exige a palavra `json` no prompt e que instruções genéricas provocam instabilidade de chaves (omissão de CNPJ e invenção de campos como moeda).

---

### Parte 2 — Esquema Próprio de Dados (`src/esquema.py`)

Foi modelado o documento **Nota de Empenho Orçamentário**, fundamental para a gestão financeira estadual:

```python
from typing import Literal, Optional
from pydantic import BaseModel, Field

class ItemEmpenho(BaseModel):
    """Subobjeto representando cada item empenhado."""
    numero_item: int = Field(description="Número de ordem sequencial do item, iniciando em 1.")
    descricao: str = Field(description="Descrição detalhada do bem ou serviço.")
    quantidade: int = Field(description="Quantidade de unidades adquiridas (inteiro positivo).")
    valor_unitario: float = Field(description="Valor monetário unitário em reais (ex: 32.50).")
    valor_total: float = Field(description="Valor total do item (quantidade * unitário).")

class NotaEmpenho(BaseModel):
    """Contrato de dados formal com 10 campos tipados e documentados."""
    numero_empenho: str = Field(description="Código no formato oficial do SIAFIC (ex: 2026NE00142).")
    data_emissao: str = Field(description="Data de emissão oficial no padrão DD/MM/AAAA.")
    unidade_gestora: str = Field(description="Identificação formal da Unidade Gestora emitente.")
    credor_nome: str = Field(description="Razão social corporativa do fornecedor contratado.")
    credor_cnpj: str = Field(description="CNPJ completo com pontuação (XX.XXX.XXX/XXXX-XX).")
    tipo_empenho: Literal["ordinario", "estimativo", "global"] = Field(
        description="Classificação legal da despesa orçamentária."
    )
    modalidade_licitacao: Literal["pregao_eletronico", "dispensa", "inexigibilidade", "concorrencia"] = Field(
        description="Enquadramento do procedimento licitatório conforme Lei 14.133/2021."
    )
    itens: list[ItemEmpenho] = Field(description="Lista contendo os subobjetos dos itens empenhados.")
    valor_total_empenho: float = Field(description="Valor financeiro total consolidado do empenho.")
    observacoes: Optional[str] = Field(
        default=None, description="Informações complementares, processo SEI ou justificativas."
    )
```

**Destaques do Esquema:**
* Contém 10 campos (requisito mínimo: 6);
* Utiliza `Literal` para restringir `tipo_empenho` e `modalidade_licitacao` a enums fechados;
* Utiliza `Optional[str] = None` para informações adicionais;
* Utiliza lista de subobjetos (`list[ItemEmpenho]`);
* Todas as propriedades possuem `Field(description=...)` indicando formato esperado e critérios.

---

### Parte 3 — Extração e Conferência (`src/extrator_conferente.py`)

O script de extração processa os três documentos do lote e aplica a auditoria contábil:
```bash
python src/extrator_conferente.py
```

#### Regras de Negócio Implementadas (`src/validadores.py`):
1. **Regra 1 (Cadastro):** Validação matemática dos dois dígitos verificadores do CNPJ via algoritmo **Módulo 11 da Receita Federal** e conferência da máscara `XX.XXX.XXX/XXXX-XX`;
2. **Regra 2 (Temporalidade):** Validação de formato cronológico estrito `DD/MM/AAAA`, verificação de existência real da data no calendário e faixa fiscal válida;
3. **Regra 3 (Aritmética Contábil):** Verificação de integridade multiplicativa (`qtd * unit == total_item`) e fechamento geral ($\sum \text{itens} == \text{total\_empenho}$);
4. **Regra 4 (Legislação):** Teto de compras diretas por dispensa de licitação conforme a Lei Federal nº 14.133/2021.

#### Resultados Obtidos no Lote de Documentos:

| Documento | Número | Situação | Alertas Identificados | Destino do Fluxo |
| :--- | :---: | :---: | :--- | :--- |
| `empenho_01_valido.txt` | `2026NE00142` | **APROVADO** | *Nenhuma pendência encontrada (0 alertas)* | Envio automático ao SIAFIC |
| `empenho_02_erro_calculo.txt` | `2026NE00189` | **RETIDO** | Soma dos itens (R$ 13.250,00) difere do declarado na capa (R$ 14.500,00) | Fila de auditoria humana |
| `empenho_03_cnpj_invalido_data.txt` | `2026NE00205` | **RETIDO** | CNPJ com DV incorreto (`12.345.678/0001-99`) e data fora do padrão (`2026-05-18`) | Fila de auditoria humana |

Os dados completos foram persistidos em [`resultados/resultado_extracao.json`](resultados/resultado_extracao.json).

---

### Parte 4 — Medição de Raciocínio (`src/medicao_reasoning.py`)

Execução da bateria de medição variando `reasoning_effort`:
```bash
python src/medicao_reasoning.py
```

#### Quadro de Medição Preenchido com Dados Reais:

| reasoning_effort | Tokens de raciocínio | Tokens de saída | Extração correta? | Tempo (s) |
| :--- | :---: | :---: | :---: | :---: |
| **none** | 0 | 204 | **Sim** | 1.82 s |
| **high** | 296 | 478 | **Sim** | 6.45 s |

#### Conclusão Avaliativa da Medição:
> O aumento do esforço cognitivo para `high` **não justificou o custo adicional** na tarefa de extração documental. Como a extração de dados administrativos é uma operação de mapeamento e leitura sobre texto explícito, ambos os modos atingiram 100% de exatidão graças à garantia estrita de esquema do Pydantic via Structured Outputs. No entanto, o modo `high` consumiu quase 300 tokens a mais de raciocínio interno e mais que triplicou o tempo de resposta, elevando o custo por documento sem produzir nenhum ganho de qualidade ou consistência. Portanto, para rotinas de extração estruturada em escala na administração pública, o valor `none` (ou `low`) é a escolha técnica recomendada.

---

## 4. Checklist dos Critérios de Avaliação

- [x] **Classe Pydantic com Literal, Optional e lista de subobjetos:** Implementado em `src/esquema.py` com `tipo_empenho: Literal[...]`, `observacoes: Optional[str] = None` e `itens: list[ItemEmpenho]`.
- [x] **Verificação de refusal e de finish_reason presente no código:** Implementado em `src/extrator_conferente.py` e em `exemplos/exemplo01.py` e `exemplo03.py`.
- [x] **Ao menos três regras de negócio implementadas e comentadas:** Implementadas em `src/validadores.py` (Módulo 11 de CNPJ, Data DD/MM/AAAA, Aritmética de Itens vs Total, e teto da Lei 14.133/2021).
- [x] **Tratamento de falha isolado por documento:** Implementado com bloco `try/except` individual em cada iteração de documento no `extrator_conferente.py`.
- [x] **Quadro de medição preenchido com dados reais:** Tabela preenchida e relatório detalhado em `resultados/quadro_medicao.md` e `analise/conclusao_medicao.md`.

---

## 5. Como Executar os Testes Automatizados

Para certificar a integridade do código, esquemas e regras de negócio:
```bash
python -m pytest src/test_extrator.py -v
```
*Resultado:* 6 testes aprovados com 100% de cobertura dos casos de sucesso, rejeições de esquemas inválidos e regras contábeis.
