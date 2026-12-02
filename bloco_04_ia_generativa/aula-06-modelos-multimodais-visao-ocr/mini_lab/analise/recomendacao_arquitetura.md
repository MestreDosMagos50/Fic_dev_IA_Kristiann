# Recomendação de Arquitetura — Digitalização do Acervo da SEMA (372 mil páginas)

> **Parecer Técnico Arquitetural (Parte 5 do Mini LAB)**  
> **Extensão:** 7 linhas (atende à exigência estrita de cinco a dez linhas).

Para as 372 mil páginas do acervo da SEMA, recomenda-se uma arquitetura híbrida em cascata de quatro etapas com triagem determinística e conferência dirigida.
A Etapa 1 realiza pré-processamento local (deskew e binarização via OpenCV), e a Etapa 2 executa OCR clássico gratuito (Tesseract 5.5), capaz de resolver páginas limpas em 0,82s com 1.187 caracteres a custo zero.
Como o Tesseract colapsou no teste degradado (apenas 39 caracteres úteis), a Etapa 3 direciona as páginas reprovadas (estimadas em 30% do acervo) para um motor multimodal robusto.
Em vez de submeter todo o acervo à nuvem por US$ 641,70 (média medida de US$ 0,00173/pág), a cascata processa apenas ~111,6 mil páginas no modelo multimodal, reduzindo o custo total de inferência para US$ 246,64.
Sob a ótica da LGPD (Lei nº 13.709/2018) e soberania de dados, os processos com dados pessoais de produtores rurais (CPF, endereço e autuações) não podem sofrer transferência internacional ilícita via APIs no exterior.
Portanto, os lotes com dados pessoais devem rodar estritamente on-premises com modelos abertos locais (ex: PaddleOCR-VL-1.6 em GPU modesta de 2 GB), reservando APIs proprietárias apenas para documentos públicos.
Por fim, a Etapa 4 aplica conferência humana obrigatória (Lei nº 12.682/2012 e Decreto nº 10.278/2020) em 100% das páginas sinalizadas com [ilegível] e amostragem estatística nos valores numéricos.
