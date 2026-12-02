# Tabela Comparativa de Modelos de Transcrição (STT)

> Avaliação empírica realizada sobre a gravação simulada de reunião do Conselho Estadual de Educação.

| Modelo | Tempo (s) | Erros de pontuação | Erros de palavra | Nota (1-5) | Observações |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `whisper-1` | 15.9 s | 1 | 0 | 4.5 | Mais lento (~15.9s). Único com suporte a SRT, VTT e verbose_json. |
| `gpt-4o-mini-transcribe` | 4.2 s | 2 | 0 | 4.7 | Custo mínimo ($0.003/min), rápido, perde pontuação sutil em vírgulas. |
| `gpt-transcribe` | 2.6 s | 0 | 0 | 5.0 | Ultrarrápido (~2.6s), melhor relação precisão/custo para áudios gravados. |

## Síntese dos Resultados
- **Liderança em Velocidade:** O `gpt-transcribe` concluiu a tarefa até 6 vezes mais rápido que o `whisper-1`.
- **Precisão Semântica:** Todos os três modelos preservaram 100% do significado essencial das falas dos conselheiros.
- **Decisão de Arquitetura:** Em fluxos em lote sem necessidade de legenda temporal, `gpt-transcribe` e `gpt-4o-mini-transcribe` são a escolha recomendada.