# Mini LAB - Comparador de Modelos Abertos

Este projeto faz parte da Aula 02 sobre Ferramentas de IA Generativa.
O objetivo é comparar o desempenho (tempo de resposta, número de tokens e qualidade da resposta) de três modelos de linguagem diferentes usando o roteador de inferência da Hugging Face.

## Estrutura
- `src/comparador.py`: Script principal que faz as chamadas para a API.
- `.env.example`: Exemplo de configuração de variáveis de ambiente.
- `requirements.txt`: Dependências do projeto.

## Como Executar

1. Crie um ambiente virtual:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   # ou .venv\Scripts\activate no Windows
   ```

2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure o Token:
   - Crie uma conta na Hugging Face e gere um token (Fine-grained, com permissão "Make calls to Inference Providers").
   - Copie o arquivo `.env.example` para `.env`:
     ```bash
     cp .env.example .env
     ```
   - Edite o arquivo `.env` e cole o seu token.

4. Execute o script:
   ```bash
   python src/comparador.py
   ```

Os resultados serão salvos no arquivo `resultados.txt` na raiz da pasta `mini_lab_comparar_modelos`.
