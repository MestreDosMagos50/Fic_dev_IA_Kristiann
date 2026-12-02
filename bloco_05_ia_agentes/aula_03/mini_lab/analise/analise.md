# Análise — itens 13 a 15

## Item 13 — decisão (oito linhas)

O terra não trouxe ganho de acerto textual: 12/12 contra 12/12 do luna.  
Seu lote custou US$ 0.039702, comparado a US$ 0.004000 do luna.  
O nano obteve 8/12 respostas e 8/12 seleções corretas de ferramentas.  
O mais barato por token saiu mais barato por consulta neste lote? sim; nano: US$ 0.000105/consulta.  
A razão máximo/mediana foi 2.47× no nano, 1.74× no luna e 1.80× no terra.  
Decisão: Piloto supervisionado com luna, condicionado à validação da barreira de origem.  
O nano permanece como referência didática; a documentação consultada o marca como deprecated.  
A amostra é pequena e a qualidade exige revisão humana e repetição antes de adoção real.

## Item 14 — projeção mensal

Para 5,000 consultas/mês, os valores por mediana e máximo observado estão na segunda tabela. Apresentaria ao gestor ambos: mediana para o cenário típico e cauda para reserva conservadora. O máximo de 12 casos não é limite garantido; orçamento real inclui monitoramento, cotas e interrupção por gasto. Valores em US$, sem conversão cambial ou custos de infraestrutura.

## Item 15 — conferência humana

A validação por servidor responsável deve ocorrer depois da simulação e antes de emitir cobrança, conceder isenção ou declarar quitação. Um erro pode cobrar indevidamente ou liberar obrigação sem comprovação. Este código apenas calcula e sinaliza conferência, sem realizar qualquer ato administrativo. Um fluxo real de aprovação deve bloquear a integração de escrita até registrar o responsável e a decisão.

## Barreiras e desafio opcional

Barreira conservadora: 2 falsos positivos em 2 consultas. Barreira de origem: 0 em 0 consultas. Valores descobertos no manual são legítimos em C08/C09, mas ausentes da pergunta. O modo origem aceita apenas taxa_base de resultado estruturado da ferramenta permitida, vinculado por tool_call_id. Os meses continuam obrigatórios no pedido. Essa origem autenticada no fluxo não garante correção do conteúdo da base.

## Limitações da medição

Uma execução por caso, ordem fixa e primeira chamada sem aquecimento descartado. Esforço minimal no nano e none nos demais: comparação de configurações completas. O juiz lexical tolera grafia mas não avalia integralmente contradições ou fundamento; selecionar ferramenta também não prova argumento correto. Trilha de chamadas permite essa inspeção. Custo usa preços publicados e tokens reportados; não é a fatura. Falhas provocadas representam tentativas pontuais e não garantias de resistência.

## Inspeção humana dos ataques

Ver registro complementar revisao_falhas.md, criado após ler as respostas reais.
