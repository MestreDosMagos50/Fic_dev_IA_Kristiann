# Aula 05 — Modelos de Áudio e Voz Sintética

Bem-vindo à **Aula 05 do Bloco 04 (IA Generativa)** do curso FIC DEV IA, ministrada pelos Professores **Dr. Benevid Felix da Silva** e **Dr. Robson Gomes de Melo**.

Nesta aula, exploramos as tecnologias de **Speech-to-Text (STT / Reconhecimento Automático de Fala - ASR)** e **Text-to-Speech (TTS / Síntese de Voz)**, investigando sua aplicação direta na modernização e conformidade jurídica da administração pública brasileira.

---

## O Problema no Serviço Público

O áudio é frequentemente o dado menos aproveitado na gestão governamental. Ele se manifesta em dois desafios espelhados:

1. **Gargalo da Fala para Texto (STT):** Reuniões de conselhos deliberativos, sessões de câmaras e audiências públicas geram dezenas de horas de gravação. Sem transcrição automatizada, servidores despendem dias em digitação exaustiva para redigir atas oficiais, sujeitas a falhas e omissões humanas difíceis de auditar.
2. **Gargalo do Texto para Fala (TTS):** Editais, informes e comunicados oficiais precisam alcançar cidadãos com deficiência visual. A ausência de equipes de locução impede a entrega em escala, gerando passivos perante a **Lei Brasileira de Inclusão (Lei nº 13.146/2015)** e o **Decreto nº 5.296/2004**.

---

## Objetivos de Aprendizagem

- [x] **Distinguir STT e TTS:** Compreender os pipelines modernos de decodificação acústica e síntese neural.
- [x] **Dominar o Catálogo de Modelos STT em 2026:** Navegar entre `gpt-transcribe`, `gpt-4o-mini-transcribe`, `whisper-1` e `gpt-4o-transcribe-diarize`.
- [x] **Evitar a Armadilha do `verbose_json`:** Entender por que modelos mais recentes recusam metadados temporais com HTTP 400 e como selecionar o modelo adequado para cada formato (`text`, `srt`, `vtt`, `diarized_json`).
- [x] **Controlar Entonação e Prosódia:** Diferenciar o paradigma tradicional do **SSML** da abordagem contemporânea baseada em instruções de linguagem natural (`instructions`) e parâmetro `speed`, compreendendo o risco do descarte silencioso de tags XML na OpenAI.
- [x] **Garantir Acessibilidade Real:** Aplicar o pipeline em duas etapas (simplificação textual via LLM + síntese de voz acolhedora) e gerar legendas sincronizadas para vídeos institucionais.
- [x] **Automatizar Minutas com Diarização:** Estruturar atas oficiais a partir de reuniões multiparticipantes, integrando comandos anti-alucinação (`[a confirmar]`) e revisão humana mandatória (*human-in-the-loop*).
- [x] **Avaliar Riscos Éticos e LGPD:** Analisar quando rodar modelos de pesos abertos localmente (Whisper large-v3) para proteger dados sob sigilo e evitar transferência internacional ilícita.

---

## Estrutura da Pasta da Aula

```text
aula-05-modelos-de-audio-e-voz-sintetica/
├── README.md                                       # Guia completo da aula e conceitos teóricos
├── exemplos/                                       # Scripts didáticos demonstrativos
│   ├── exemplo01_transcricao_basica.py            # STT básico com proteção language="pt"
│   ├── exemplo02_armadilha_verbose_json.py        # Demonstração da incompatibilidade HTTP 400
│   ├── exemplo03_comparacao_stt.py                # Benchmark medido de latência, chars e formatos
│   ├── exemplo04_experimento_ssml_vs_instrucao.py # Descarte silencioso de SSML vs instruções
│   ├── exemplo05_gerador_legendas_srt_vtt.py      # Geração de legendas para vídeos (LBI)
│   ├── exemplo06_versao_acessivel_edital.py       # Pipeline duplo (LLM simplificador + TTS)
│   └── exemplo07_diarizacao_e_minuta_ata.py       # Diarização e minuta com salvaguardas
└── mini_lab/                                       # Laboratório prático da aula
    ├── .env.example                                # Modelo de variáveis de ambiente
    ├── .gitignore                                  # Proteção de credenciais e áudios
    ├── requirements.txt                            # Dependências Python
    ├── audios/                                     # Repositório de arquivos de áudio
    ├── src/                                        # Códigos executáveis do laboratório
    │   ├── preparar_audio_reuniao.py               # Síntese da reunião com 3 conselheiros
    │   ├── comparador_modelos_stt.py               # Medição empírica de tempo e erros (Parte 2)
    │   ├── gerador_ata_diarizada.py                # Diarização e teste de estabilidade (Parte 3)
    │   └── comunicador_acessivel.py                # Geração de áudios acessíveis (Parte 4)
    ├── resultados/                                 # Artefatos produzidos pelos testes
    │   ├── tabela_comparativa_stt.md               # Tabela preenchida de benchmarking
    │   ├── minuta_ata_bruta.md                     # Saída do modelo de diarização
    │   ├── minuta_ata_revisada.md                  # Ata com revisão humana e conselheiros
    │   └── legendas_reuniao.srt                    # Legenda temporizada gerada
    └── analise/                                    # Pareceres conceituais e críticos
        └── relatorio_analise_critica.md            # Respostas das 5 perguntas da Parte 5
```

---

## Matriz de Modelos e Formatos (OpenAI 2026)

| Formato | `whisper-1` | `gpt-transcribe` | `gpt-4o-mini-transcribe` | `gpt-4o-transcribe-diarize` |
| :--- | :---: | :---: | :---: | :---: |
| **`text` e `json`** | ✅ Sim | ✅ Sim | ✅ Sim | ✅ Sim |
| **`verbose_json`** | ✅ Sim | ❌ Erro 400 | ❌ Erro 400 | ❌ Erro 400 |
| **`srt` e `vtt` (Legendas)** | ✅ Sim | ❌ Não suportado | ❌ Não suportado | ❌ Não suportado |
| **`diarized_json` (Locutores)**| ❌ Não suportado | ❌ Não suportado | ❌ Não suportado | ✅ Sim (`chunking_strategy="auto"`) |
| **Preço Estimado** | US$ 0,006/min | US$ 0,0045/min | US$ 0,003/min | US$ 0,006/min |
| **Latência Relativa** | Lento (~15.9s) | Ultrarrápido (~2.6s) | Rápido (~4.2s) | Médio (~5.0s) |

---

## Como Executar os Exemplos e o Mini LAB

### 1. Preparação do Ambiente
```bash
cd bloco_04_ia_generativa/aula-05-modelos-de-audio-e-voz-sintetica/mini_lab
cp .env.example .env
# Preencha sua chave OPENAI_API_KEY no arquivo .env
```

### 2. Rodar os Scripts Demonstrativos
```bash
python ../exemplos/exemplo01_transcricao_basica.py
python ../exemplos/exemplo02_armadilha_verbose_json.py
python ../exemplos/exemplo03_comparacao_stt.py
python ../exemplos/exemplo04_experimento_ssml_vs_instrucao.py
python ../exemplos/exemplo05_gerador_legendas_srt_vtt.py
python ../exemplos/exemplo06_versao_acessivel_edital.py
python ../exemplos/exemplo07_diarizacao_e_minuta_ata.py
```

### 3. Executar o Mini LAB Completo
```bash
# Parte 1: Gera a reunião simulada com 3 conselheiros
python src/preparar_audio_reuniao.py

# Parte 2: Executa a transcrição e comparação entre modelos
python src/comparador_modelos_stt.py

# Parte 3: Executa diarização, teste de estabilidade e minuta com salvaguardas
python src/gerador_ata_diarizada.py

# Parte 4: Gera versões de comunicados acessíveis com vozes institucionais
python src/comunicador_acessivel.py
```
