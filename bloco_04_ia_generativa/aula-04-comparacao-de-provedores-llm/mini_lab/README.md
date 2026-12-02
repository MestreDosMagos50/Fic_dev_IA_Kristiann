# Mini LAB — Comparação de Provedores de LLM: Latência, Custo e Qualidade

Este projeto integra a **Aula 04 do Bloco 04 (IA Generativa)**. O laboratório compara diferentes destinos de inferência (provedores diretos como OpenAI e Groq, e roteadores multi-provedor como Hugging Face Inference Router) mensurando empíricamente:
- **Latência individual** de resposta (segundos).
- **Consumo de tokens** (prompt vs completion).
- **Custo financeiro estimado** por chamada (tabela de preços oficial em US$/1M tokens).
- **Qualidade, correção gramatical e precisão factual** em português brasileiro (com foco no setor público).

---

## Estrutura do Laboratório

```text
aula-04-comparacao-de-provedores-llm/
├── README.md                                 # Guia geral da Aula 04
├── exemplos/
│   ├── exemplo01_chamada_groq.py             # Chamada direta Groq LPU
│   ├── exemplo02_chamada_roteador_hf.py      # Chamada roteador Hugging Face
│   ├── exemplo03.py                          # Padrão de destino mono-variável
│   └── exemplo04.py                          # Descoberta dinâmica de provedores e preços
└── mini_lab/
    ├── .env.example                          # Template das chaves de API
    ├── .gitignore                            # Protege credenciais (.env) e venv
    ├── requirements.txt                      # Dependências (openai, python-dotenv, requests)
    ├── src/
    │   ├── tabela_precos.py                  # Tabela oficial de tarifas dos provedores
    │   └── comparador_provedores.py          # Script principal com bateria de testes e try/except
    ├── desafio_opcional/
    │   ├── comparador_configuravel.py        # Script refatorado com seletor único (DESTINO_ATIVO)
    │   └── analise_contratacao_direta_vs_roteador.md # Parecer institucional (Custo, Previsibilidade, LGPD)
    ├── analise/
    │   ├── quadro_comparativo.md             # Tabela com as medições e notas
    │   └── conclusao.md                      # Conclusão crítica (5 a 10 linhas)
    └── resultados/
        └── resultados_execucao.txt           # Log completo da execução dos testes
```

---

## Como Executar

### 1. Configurar o Ambiente Virtual e Dependências
```bash
cd mini_lab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configurar as Chaves no `.env`
Copie o modelo e preencha suas chaves:
```bash
cp .env.example .env
```
Variáveis suportadas:
- `HF_TOKEN`: Token de inferência da Hugging Face.
- `GROQ_API_KEY`: Chave de API gratuita da Groq (`console.groq.com`).
- `OPENAI_API_KEY`: Chave de API da OpenAI (`platform.openai.com`).

### 3. Descobrir Provedores Ativos Hoje (Parte 1)
```bash
python ../exemplos/exemplo04.py
```

### 4. Executar o Comparador Principal (Parte 2)
```bash
python src/comparador_provedores.py
```
O script testará cada destino para as 3 perguntas oficiais, tratando exceções (erros 401, 402 ou indisponibilidade) sem parar a execução, e gerará `resultados/resultados_execucao.txt`.

### 5. Executar o Desafio Opcional (Parte 4)
Alterne o destino pela variável `DESTINO_ATIVO` no código ou passe o argumento via linha de comando:
```bash
python desafio_opcional/comparador_configuravel.py --destino groq
python desafio_opcional/comparador_configuravel.py --destino openai
python desafio_opcional/comparador_configuravel.py --destino hf_cheapest
```

Consulte os resultados analíticos e reflexões em `analise/quadro_comparativo.md`, `analise/conclusao.md` e `desafio_opcional/analise_contratacao_direta_vs_roteador.md`.
