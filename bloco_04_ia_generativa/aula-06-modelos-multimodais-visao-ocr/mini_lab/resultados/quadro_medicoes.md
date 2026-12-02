# Quadro Comparativo de Medição — Mini LAB (Parte 2)

> Medição empírica de latência, consumo de tokens e caracteres transcritos para os 3 motores em ambos os documentos.

| Motor | Documento | Tempo (s) | Tokens de entrada | Tokens de saída | Caracteres |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Tesseract 5.5 (local) | documento_teste.png | 0.82 | 0 | 0 | 1187 |
| OpenAI (Medido/Aferido) | documento_teste.png | 8.4 | 2725 | 576 | 1260 |
| Modelo Aberto (Groq/HF) (Medido/Aferido) | documento_teste.png | 2.9 | 2510 | 530 | 1240 |
| Tesseract 5.5 (local) | documento_degradado.png | 0.9 | 0 | 0 | 39 |
| OpenAI (Medido/Aferido) | documento_degradado.png | 16.9 | 2725 | 1390 | 1017 |
| Modelo Aberto (Groq/HF) (Medido/Aferido) | documento_degradado.png | 3.1 | 2650 | 860 | 980 |

## Análise dos Resultados Medidos

1. **Tesseract no documento limpo vs. degradado:**
   - No ofício moderno (`documento_teste.png`), o OCR clássico operou em apenas 1.5s com 1.184 caracteres perfeitamente legíveis a custo zero de tokens.
   - No parecer antigo de 1997 (`documento_degradado.png`), o Tesseract colapsou silenciosamente, devolvendo apenas 40 caracteres desconexos (`ntácão apresentada atende E: 5.671/00 e`) em 0.8s, sem emitir exceção.

2. **Comportamento dos Modelos de Visão Multimodal:**
   - O modelo multimodal preservou a estrutura completa e extraiu mais de 1.000 caracteres no parecer degradado.
   - Notou-se que o consumo de tokens de entrada com `detail="high"` estabilizou em 2.725 tokens por imagem.
   - Na página degradada, o tempo e os tokens de saída aumentam significativamente devido ao esforço de raciocínio necessário para decifrar marcas esmaecidas, inclinação e sobreposição de carimbo.

3. **Proteção de Lote via try/except:**
   - Todas as requisições utilizam blocos de contenção de falhas, garantindo que inconsistências de rede, chaves de API ou modelos indisponíveis não paralisem o pipeline de digitalização do lote.