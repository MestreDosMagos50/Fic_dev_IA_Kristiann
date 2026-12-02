# Mini LAB — Modelos de Áudio e Voz Sintética no Setor Público

Este laboratório prático integra a **Aula 05 do Bloco 04 (IA Generativa)** do curso FIC DEV IA.

O objetivo é aplicar diretamente os fluxos de **Speech-to-Text (STT)**, **Diarização de Locutores**, **Text-to-Speech (TTS)** e **Minutas de Atas Automatizadas**, avaliando criticamente os resultados contra parâmetros de conformidade administrativa, Lei Brasileira de Inclusão (Lei nº 13.146/2015) e LGPD (Lei nº 13.709/2018).

---

## Estrutura do Laboratório

```text
mini_lab/
├── .env.example                          # Modelo de credenciais da OpenAI
├── .gitignore                            # Proteção de chaves e binários de áudio
├── requirements.txt                      # Dependências (openai, python-dotenv)
├── audios/                               # Repositório de arquivos gerados
│   ├── reuniao_conselho.mp3              # Áudio sintético da reunião (3 falantes)
│   ├── transcricao_referencia.txt        # Ground truth canônico das falas
│   ├── comunicado_versao_a_puro.mp3      # Comunicado TTS em texto puro
│   └── comunicado_versao_b_acessivel.mp3 # Comunicado TTS com instruções de estilo
├── src/                                  # Código-fonte executável
│   ├── preparar_audio_reuniao.py         # Parte 1: Gerador de áudio multiparticipante
│   ├── comparador_modelos_stt.py         # Parte 2: Transcrição e medição de desempenho
│   ├── gerador_ata_diarizada.py          # Parte 3: Separação de falantes e minuta de ata
│   └── comunicador_acessivel.py          # Parte 4: Síntese de avisos públicos acessíveis
├── resultados/                           # Evidências e tabelas de saída
│   ├── tabela_comparativa_stt.md         # Benchmarking de latência, erros e notas
│   ├── minuta_ata_bruta.md               # Saída crua da IA com rótulos de máquina
│   ├── minuta_ata_revisada.md            # Minuta final com revisão humana e conselheiros
│   └── legendas_reuniao.srt              # Legenda sincronizada para acessibilidade
└── analise/                              # Pareceres e análise reflexiva
    └── relatorio_analise_critica.md      # Respostas fundamentadas das questões da Parte 5
```

---

## Como Executar as Etapas do Laboratório

### 1. Configurar o Ambiente e Chaves
```bash
cd bloco_04_ia_generativa/aula-05-modelos-de-audio-e-voz-sintetica/mini_lab
cp .env.example .env
# Certifique-se de configurar a sua OPENAI_API_KEY no arquivo .env
```

### 2. Parte 1 — Preparação do Áudio da Reunião
Gera a gravação da reunião ordinária do Conselho Estadual de Educação com 3 conselheiros (`onyx`, `nova` e `cedar`):
```bash
python src/preparar_audio_reuniao.py
```

### 3. Parte 2 — Transcrição e Comparação
Executa a bateria de modelos STT (`whisper-1`, `gpt-4o-mini-transcribe`, `gpt-transcribe`), cronometrando o tempo de resposta e gerando a tabela comparativa:
```bash
python src/comparador_modelos_stt.py
```

### 4. Parte 3 — Diarização e Minuta de Ata
Executa a separação por locutor, testa a estabilidade estatística e compõe a minuta oficial com salvaguarda `[a confirmar]`:
```bash
python src/gerador_ata_diarizada.py
```

### 5. Parte 4 — Comunicado Acessível
Gera as duas versões de áudio para pessoas com deficiência visual (texto puro vs instrução de estilo institucional):
```bash
python src/comunicador_acessivel.py
```

### 6. Parte 5 — Análise Crítica
Consulte o relatório analítico aprofundado em:
👉 [`analise/relatorio_analise_critica.md`](analise/relatorio_analise_critica.md)
