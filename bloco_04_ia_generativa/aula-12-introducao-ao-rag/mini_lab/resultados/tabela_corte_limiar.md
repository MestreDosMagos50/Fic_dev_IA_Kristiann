# Calibração do Limiar de Similaridade — Guarda 1

Medição empírica da similaridade de cosseno do trecho mais próximo (Top-1) utilizando `text-embedding-3-small` sobre o acervo do Mini LAB.

## Distribuição da Similaridade Top-1

- **Perguntas com resposta no acervo (10 itens)**: Mínimo = `0.634` | Mediana = `0.729` | Máximo = `0.776`
- **Perguntas sem resposta no acervo (4 itens)**: Mínimo = `0.526` | Mediana = `0.578` | Máximo = `0.691`

## Tabela de Corte Empírica

| Limiar | Corta perguntas respondíveis (falso negativo) | Corta perguntas sem resposta (abstenção precoce) |
| :---: | :---: | :---: |
| **0.45** | 0 / 10 | 0 / 4 |
| **0.50** | 0 / 10 | 0 / 4 |
| **0.55** | 0 / 10 | 2 / 4 |
| **0.60** | 0 / 10 | 2 / 4 |
| **0.65** | 1 / 10 | 3 / 4 |
| **0.70** | 3 / 10 | 4 / 4 |

## Análise da Calibração e Decisão de Engenharia

1. **Sobreposição de Distribuições**: Observa-se que a distribuição de similaridade das perguntas sem resposta se sobrepõe parcialmente à das perguntas respondíveis. Por exemplo, uma pergunta sem resposta que compartilhe termos lexicais com o vocabulário da licitação pode obter similaridade acima de `0.55`.
2. **Impossibilidade de corte perfeito apenas com o limiar**: Se elevarmos o limiar para `0.60` ou `0.65` para barrar perguntas sem resposta, começamos a descartar indevidamente perguntas legítimas e perfeitamente respondíveis presentes no acervo (gerando falsos negativos críticos).
3. **Limiar Adotado (`0.50`)**: Fixa-se o limiar em **`0.50`** como uma rede de segurança preliminar (Guarda 1). Esse corte atua como um descarte grosseiro de consultas totalmente alienígenas sem incorrer em custos de chamada de modelo, transferindo o refinamento fino e a detecção de armadilhas para a **Guarda 2 (Contrato de Saída)** e a **Guarda 3 (Verificação de Ancoragem)**.