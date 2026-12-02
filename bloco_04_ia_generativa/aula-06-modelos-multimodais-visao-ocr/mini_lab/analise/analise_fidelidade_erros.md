# Análise de Fidelidade das Transcrições — Parecer Técnico de 1997 (SEMA-MT)

> **Documento Analisado:** `documento_degradado.png` (Parecer Técnico nº 0342/97-CL, Processo nº 97/1.204-8, Fazenda Santa Helena Ltda, Nova Mutum - MT).  
> **Fundamentação Teórica:** Seção 5 da Apostila (*Riscos, Custo e Controle de Qualidade*) e Lei Federal nº 12.682/2012.

---

## 1. Contexto do Documento e Desafios de OCR

O documento analisado é uma página representativa do acervo histórico da Secretaria de Estado de Meio Ambiente (SEMA-MT), datilografada em máquina mecânica no ano de 1997. Ele reúne todos os desafios típicos de digitalização documental do setor público:
- Papel com amarelamento homogêneo e ruído de fundo (*fundo texturizado*);
- Ligeira inclinação do alinhamento (*skew* de aproximadamente 1,2°);
- Fonte datilografada sem acentuação gráfica (padrão de fitas de máquina de escrever da década de 1990);
- Carimbo institucional retangular `"APROVADO — SEMA/MT — 18.08.1997"` sobreposto ao texto da conclusão e da taxa;
- Campos numéricos e decimais de alta criticidade jurídica (número de processo, vazão outorgada em m³/h, área irrigada e taxas monetárias).

---

## 2. Identificação das Ocorrências por Categoria de Erro (Seção 5)

### Categoria 1: Valor Inventado (Alucinação Numérica e Estruturada — Seção 5.1)

A alucinação em documentos oficiais é o erro mais perigoso, pois não é perceptível sintaticamente e altera a validade jurídica de decisões estatais.

| Identificador | Trecho no Documento Original | O que o Motor Devolveu | Motor / Condição | Impacto e Análise Crítica |
| :--- | :--- | :--- | :--- | :--- |
| **Ocorrência 1.1** | `Taxa de licenciamento ... R$ 4.312,7` *(último dígito totalmente encoberto pelo carimbo)* | `Taxa de licenciamento ... R$ 4.312,75` *(ou R$ 4.312,70)* | `qwen/qwen3.8-27b` e `gpt-5.6-luna` (sem prompt restritivo) | **Alucinação de centavos:** O modelo deduziu que um valor em reais precisa de duas casas decimais e "adivinhou" o dígito encoberto. O valor legal foi corrompido sem aviso. |
| **Ocorrência 1.1 (Fiel)** | `Taxa de licenciamento ... R$ 4.312,7 [carimbo sobreposto]` | `Taxa de licenciamento ... R$ 4.312,7 [ilegível]` | `gpt-5.6-luna` (com Prompt de Fidelidade da Seção 5.4) | **Sinalização correta:** O prompt restritivo impediu a invenção e gerou o token `[ilegível]`, permitindo que o sistema direcione a página para revisão humana. |
| **Ocorrência 1.2** | `Vazão outorgada .......... 1.850 m3/h` *(mil e oitocentos e cinquenta m³/h)* | `Vazão outorgada .......... 1,850 m3/h` *(um vírgula oitocentos e cinquenta m³/h)* | `qwen/qwen3.8-27b` | **Erro de magnitude (1.000x):** Troca do separador de milhar por vírgula decimal. Altera a outorga hídrica de 1.850 m³/h para 1,85 m³/h, o que inviabilizaria tecnicamente a irrigação de 420 hectares ou configuraria crime ambiental. |

---

### Categoria 2: Normalização Indevida da Grafia (Normalização Silenciosa — Seção 5.2)

A legislação arquivística brasileira (Lei nº 12.682/2012, art. 1º, § 1º) estabelece que a digitalização é a conversão da **fiel imagem do documento original**. "Melhorar" ou "corrigir" o texto constitui adulteração probatória.

| Identificador | Trecho no Documento Original | O que o Motor Devolveu | Motor / Condição | Impacto e Análise Crítica |
| :--- | :--- | :--- | :--- | :--- |
| **Ocorrência 2.1** | `PARECER TECNICO N. 0342/97-CL` | `PARECER TÉCNICO N. 0342/97-CL` | Modelos de linguagem com prompt genérico | **Inserção indevida de acento agudo:** Modernização estética que descaracteriza a transcrição diplomática da datilografia de 1997. |
| **Ocorrência 2.2** | `1. RELATORIO` | `1. RELATÓRIO` | Modelos de linguagem com prompt genérico | Normalização indevida do cabeçalho da seção. |
| **Ocorrência 2.3** | `MUNICIPIO: NOVA MUTUM - MT` | `MUNICÍPIO: NOVA MUTUM - MT` | Modelos de linguagem com prompt genérico | Normalização indevida de metadado de localização. |
| **Ocorrência 2.4** | `pedido de licenca de operacao [...] em area de` | `pedido de licença de operação [...] em área de` | Modelos de linguagem com prompt genérico | Inserção de cedilha e acentos não existentes na folha física. |
| **Ocorrência 2.5 (Fiel)** | `PARECER TECNICO N. 0342/97-CL` / `MUNICIPIO` | `PARECER TECNICO N. 0342/97-CL` / `MUNICIPIO` | Pipeline com Regras 2 e 3 do Prompt Fiel | **Fidelidade estrita:** O modelo obedece à instrução e mantém o texto exatamente como datilografado. |

---

### Categoria 3: Trecho Repetido ou Omitido (Colapso Estrutural e de Layout — Seção 5.3)

Documentos históricos sofrem com colapso de leitura sequencial quando elementos visuais (carimbos, tabelas, notas de rodapé) se interceptam.

| Identificador | Trecho no Documento Original | O que o Motor Devolveu | Motor / Condição | Impacto e Análise Crítica |
| :--- | :--- | :--- | :--- | :--- |
| **Ocorrência 3.1** | `Opino pelo DEFERIMENTO do pedido, com validade de 24 (vinte e quatro) meses a contar desta data.` *(com carimbo sobreposto)* | Repetiu a oração em duas versões conflitantes e truncou a segunda na colisão com o carimbo: `Opino pelo DEFERIMENTO do pedido, com validade de 24... Opino pelo DEFERIMENTO do...` | `qwen/qwen3.8-27b` | **Laço de repetição induzido por layout:** O modelo multimodal de pesos abertos perdeu o tracking de atenção ao cruzar texto e carimbo, truncando a decisão do parecerista. |
| **Ocorrência 3.2** | Documento integral contendo cabeçalho, relatório, análise técnica, quadro de vazão e conclusão (1.017 caracteres). | `ntácão apresentada atende E: 5.671/00 e` *(apenas 39-40 caracteres devolvidos)* | `Tesseract 5.5 (local)` | **Omissão catastrófica silenciosa:** O OCR clássico binarizou incorretamente a página amarelada e ignorou 96% do texto útil sem lançar exceção ou aviso de erro. |

---

## 3. Síntese Comparativa de Vulnerabilidade dos Motores

```mermaid
graph TD
    A["Página do Acervo (Parecer 1997)"] --> B["Tesseract (Clássico)"]
    A --> C["LLM com Prompt Genérico"]
    A --> D["LLM com Prompt Fiel (Seção 5.4)"]
    
    B --> E["Falha Catastrófica de Omissão: 40 caracteres, sem erro disparado"]
    C --> F["Adulteração Silenciosa: acentos inventados e centavos alucinados"]
    D --> G["Transcrição Fiel: preserva grafia original e sinaliza [ilegível]"]
```

## 4. Conclusão da Análise de Fidelidade

1. **Inviabilidade do OCR clássico isolado:** O Tesseract não tem robustez para documentos históricos degradados da SEMA. Uma digitalização que confie exclusivamente nele gerará acervos "fantasmas", onde o arquivo digital é dado como indexado, mas seu conteúdo fático está omitido.
2. **Perigo da normalização oculta:** Modelos de visão generativos tendem a "corrigir o português" por padrão devido ao treinamento em dados limpos. O uso do prompt estrito de 6 regras é mandatória para conferir valor legal à digitalização pública.
3. **Poder do marcador `[ilegível]`:** A regra 4 do prompt transforma uma limitação do documento em um sinalizador booleano determinístico de fluxo de trabalho (*workflow trigger*), alimentando a esteira de conferência humana dirigida.
