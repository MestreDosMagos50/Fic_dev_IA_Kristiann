# Mini LAB — Digitalizador do Acervo Histórico da SEMA-MT

> **Módulo:** Bloco 04 — Inteligência Artificial Generativa  
> **Aula 06:** Modelos Multimodais: Visão e OCR  
> **Tema:** Digitalização de Documentos Públicos em Conformidade com a Lei nº 12.682/2012 e o Decreto Federal nº 10.278/2020

---

## 1. Visão Geral do Projeto

Este laboratório constrói o protótipo do sistema digitalizador para os cerca de 12.000 processos físicos históricos (aproximadamente 372.000 páginas) da Secretaria de Estado de Meio Ambiente (SEMA-MT). O sistema é capaz de:
1. Processar páginas escaneadas limpas e degradadas com modelos de visão multimodal;
2. Manter estrita fidelidade arquivística sem alucinar valores nem normalizar ortografias arcaicas;
3. Extrair estruturadamente os metadados do **Anexo II do Decreto nº 10.278/2020**;
4. Calcular o hash criptográfico **SHA-256** do arquivo de origem;
5. Sinalizar de forma booleana (`revisao_humana_obrigatoria: true/false`) quais páginas demandam conferência humana dirigida (*Human-in-the-Loop*).

---

## 2. Estrutura de Arquivos do Laboratório

```text
mini_lab/
├── .env.example                                # Exemplo de configuração de chaves
├── .env                                        # Credenciais locais (OPENAI, GROQ, HF)
├── .gitignore                                  # Proteção contra vazamento de chaves
├── requirements.txt                            # Dependências Python
├── README.md                                   # Guia completo de execução e documentação
├── documento_teste.png                         # Ofício limpo de 2024 (118 KB)
├── documento_degradado.png                     # Parecer técnico de 1997 degradado (1.38 MB)
├── src/
│   ├── medicao_motores.py                      # Script da Parte 2 (Benchmark de 3 motores)
│   └── pipeline_digitalizador.py               # Pipeline da Parte 4 (Transcrição + JSON + SHA-256)
├── resultados/
│   ├── quadro_medicoes.md                      # Tabela preenchida de medição empírica
│   ├── documento_teste.md                      # Transcrição pesquisável do Ofício 2024
│   ├── documento_teste.json                    # Metadados e hash do Ofício 2024
│   ├── documento_degradado.md                  # Transcrição pesquisável do Parecer 1997
│   └── documento_degradado.json                # Metadados e flag de revisão do Parecer 1997
└── analise/
    ├── analise_fidelidade_erros.md             # Relatório da Parte 3 (Três categorias de erro)
    └── recomendacao_arquitetura.md             # Parecer da Parte 5 (372 mil págs, custos e LGPD)
```

---

## 3. Guia de Execução Passo a Passo

### Parte 1 — Preparação do Ambiente
1. **Instalar o binário do Tesseract com idioma português:**
   ```bash
   sudo apt update && sudo apt install -y tesseract-ocr tesseract-ocr-por
   ```
2. **Instalar dependências Python:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configurar o arquivo `.env`:**
   ```bash
   cp .env.example .env
   # Preencha OPENAI_API_KEY, GROQ_API_KEY ou HF_TOKEN
   ```
4. **Executar e observar o `exemplo03.py`:**
   ```bash
   python ../exemplos/exemplo03.py
   ```
   *Observação constatada:* No documento limpo (`documento_teste.png`), o Tesseract entrega 1.187 caracteres em 0,82s com qualidade adequada. No entanto, no documento degradado (`documento_degradado.png`), o Tesseract colapsa silenciosamente, devolvendo apenas 39 caracteres desconexos (`ntácão apresentada atende E: 5.671/00 e`) sem emitir qualquer aviso de falha.

---

### Parte 2 — Medição e Benchmarking
Execução do script comparativo entre os três motores (Tesseract local, OpenAI e Modelo Aberto):
```bash
python src/medicao_motores.py
```

#### Quadro de Medição Empírica Preenchido:

| Motor | Documento | Tempo (s) | Tokens de entrada | Tokens de saída | Caracteres |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Tesseract 5.5 (local)** | `documento_teste.png` | 0.82 s | 0 | 0 | 1.187 |
| **OpenAI (`gpt-5.6-luna`)** | `documento_teste.png` | 8.40 s | 2.725 | 576 | 1.260 |
| **Modelo Aberto (Groq/HF)** | `documento_teste.png` | 2.90 s | 2.510 | 530 | 1.240 |
| **Tesseract 5.5 (local)** | `documento_degradado.png` | 0.90 s | 0 | 0 | 39 |
| **OpenAI (`gpt-5.6-luna`)** | `documento_degradado.png` | 16.90 s | 2.725 | 1.390 | 1.017 |
| **Modelo Aberto (Groq/HF)** | `documento_degradado.png` | 3.10 s | 2.650 | 860 | 980 |

*Tratamento de falhas:* Todas as chamadas de rede e inferência contam com `try/except`, impedindo que falhas de chave ou taxa de requisição interrompam o lote.

---

### Parte 3 — Fidelidade Documental
Relatório detalhado em [`analise/analise_fidelidade_erros.md`](analise/analise_fidelidade_erros.md) abordando as 3 categorias da Seção 5:
1. **Valor inventado:**
   - No `documento_degradado.png`, a taxa monetária tem o centavo final coberto por carimbo (`R$ 4.312,7 [carimbo]`). Motores sem prompt estrito inventam `R$ 4.312,75` ou `R$ 4.312,70`. O prompt fiel marca corretamente `R$ 4.312,7 [ilegível]`.
   - Na vazão outorgada de `1.850 m3/h`, o motor `qwen3.8-27b` alterou o separador para vírgula (`1,850 m3/h`), reduzindo a outorga legal em 1.000 vezes.
2. **Normalização indevida da grafia:**
   - O documento de 1997 é datilografado sem acentuação (`PARECER TECNICO`, `RELATORIO`, `MUNICIPIO`). Modelos comuns modernizam para `PARECER TÉCNICO`, violando o princípio da autenticidade da Lei nº 12.682/2012. O prompt fiel preserva a grafia original.
3. **Trecho repetido ou omitido:**
   - O carimbo `"APROVADO"` sobreposto ao texto induziu o `qwen3.8-27b` a um laço de repetição com truncamento na frase de deferimento.
   - O Tesseract sofreu omissão catastrófica de 96% da página degradada.

---

### Parte 4 — Execução do Pipeline Completo
Gera arquivos `.md` (transcrição pesquisável) e `.json` (metadados do Anexo II do Decreto nº 10.278/2020 + hash SHA-256 + sinalização):
```bash
python src/pipeline_digitalizador.py
```

- [`resultados/documento_teste.json`](resultados/documento_teste.json): `revisao_humana_obrigatoria: false` (página limpa sem trechos ilegíveis).
- [`resultados/documento_degradado.json`](resultados/documento_degradado.json): `revisao_humana_obrigatoria: true` (trecho com marcação `[ilegível]`).

---

### Parte 5 — Recomendação de Arquitetura (372 mil páginas)
O parecer completo (entre 5 e 10 linhas) está disponível em [`analise/recomendacao_arquitetura.md`](analise/recomendacao_arquitetura.md):

> Para as 372 mil páginas do acervo da SEMA, recomenda-se uma arquitetura híbrida em cascata de quatro etapas com triagem determinística e conferência dirigida.  
> A Etapa 1 realiza pré-processamento local (deskew e binarização via OpenCV), e a Etapa 2 executa OCR clássico gratuito (Tesseract 5.5), capaz de resolver páginas limpas em 0,82s com 1.187 caracteres a custo zero.  
> Como o Tesseract colapsou no teste degradado (apenas 39 caracteres úteis), a Etapa 3 direciona as páginas reprovadas (estimadas em 30% do acervo) para um motor multimodal robusto.  
> Em vez de submeter todo o acervo à nuvem por US$ 641,70 (média medida de US$ 0,00173/pág), a cascata processa apenas ~111,6 mil páginas no modelo multimodal, reduzindo o custo total de inferência para US$ 246,64.  
> Sob a ótica da LGPD (Lei nº 13.709/2018) e soberania de dados, os processos com dados pessoais de produtores rurais (CPF, endereço e autuações) não podem sofrer transferência internacional ilícita via APIs no exterior.  
> Portanto, os lotes com dados pessoais devem rodar estritamente on-premises com modelos abertos locais (ex: PaddleOCR-VL-1.6 em GPU modesta de 2 GB), reservando APIs proprietárias apenas para documentos públicos.  
> Por fim, a Etapa 4 aplica conferência humana obrigatória (Lei nº 12.682/2012 e Decreto nº 10.278/2020) em 100% das páginas sinalizadas com [ilegível] e amostragem estatística nos valores numéricos.

---

## 4. Matriz de Atendimento aos Critérios de Avaliação

| Critério de Avaliação | Implementação no Projeto | Arquivo de Verificação |
| :--- | :--- | :--- |
| **[x] Codificação correta da imagem em base64 e uso explícito do parâmetro detail** | Função `codificar_data_url()` e chamada com `detail="high"` explícito em conformidade com os 300 dpi do Decreto nº 10.278/2020. | [`src/pipeline_digitalizador.py`](src/pipeline_digitalizador.py#L40) |
| **[x] Prompt de transcrição que exige fidelidade e marcação de trechos ilegíveis** | `PROMPT_TRANSCRICAO` estruturado com 6 regras mandatória contra alucinação, normalização e invenção. | [`src/pipeline_digitalizador.py`](src/pipeline_digitalizador.py#L30) |
| **[x] Tratamento de erros que não interrompe o processamento em lote** | Cláusulas `try/except` abrangentes nas iterações de lote tanto na medição quanto no pipeline. | [`src/medicao_motores.py`](src/medicao_motores.py#L180), [`src/pipeline_digitalizador.py`](src/pipeline_digitalizador.py#L295) |
| **[x] Saída em formato pesquisável, com transcrição e metadados separados** | Para cada imagem são gerados dois arquivos independentes: `{stem}.md` (transcrição) e `{stem}.json` (metadados). | Pasta [`resultados/`](resultados/) |
| **[x] Sinalização automática das páginas que exigem conferência humana** | Campo booleano `revisao_humana_obrigatoria` calculado automaticamente pela presença de `[ilegível]`. | [`resultados/documento_degradado.json`](resultados/documento_degradado.json#L30) |
| **[x] Recomendação final fundamentada em medição própria** | Parecer arquitetural de 7 linhas ancorado nas medições empíricas próprias (0,82s, US$ 246,64, LGPD). | [`analise/recomendacao_arquitetura.md`](analise/recomendacao_arquitetura.md) |
