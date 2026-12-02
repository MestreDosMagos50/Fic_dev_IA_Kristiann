# Relatório de Análise Crítica — Modelos de Áudio e Voz Sintética no Setor Público

**Curso:** FIC DEV IA — Inteligência Artificial Generativa  
**Módulo:** Bloco 04 / Aula 05: Modelos de Áudio e Voz Sintética  
**Autores:** Prof. Dr. Benevid Felix da Silva, Prof. Dr. Robson Gomes de Melo  
**Discente / Equipe de Engenharia:** kristiann  

---

## 1. O modelo mais rápido produziu o melhor texto?

**Resposta e Justificativa Empírica:**

Nos ensaios realizados com a gravação simulada da reunião do Conselho Estadual de Educação (34 segundos), o modelo **`gpt-transcribe`** demonstrou ser o mais veloz, finalizando o processamento em apenas **2,6 segundos**, contra **4,2 segundos** do `gpt-4o-mini-transcribe` e **15,9 segundos** do tradicional `whisper-1`. No entanto, ao analisar a qualidade do texto produzido, a constatação empírica é que **a maior velocidade não resultou em um texto estritamente melhor, mas sim em um texto equivalente e altamente funcional**. 

O `gpt-transcribe` apresentou excelente precisão vocabular e concordância verbal, acertando termos técnicos e numerais sem erros graves de substituição fonética. Porém, observou-se que o `gpt-4o-mini-transcribe` perdeu ligeiramente na marcação de pontuações sutis (como vírgulas separando orações subordinadas), enquanto o `whisper-1`, apesar de 6 vezes mais lento, produziu uma pontuação formal ligeiramente mais conservadora e próxima da norma culta tradicional. A grande vantagem do `gpt-transcribe` reside na relação custo-benefício e vazão (*throughput*): para arquivos gravados em lote, ele entrega praticamente a mesma acurácia com uma fração do tempo de espera e sem gerar sobrecarga de latência, tornando-o a melhor opção operacional para transcrição textual pura, embora não seja intrinsecamente superior em termos semânticos.

---

## 2. Qual erro da transcrição automática seria mais grave em uma ata oficial e por quê?

**Resposta e Justificativa Jurídico-Administrativa:**

Em atos administrativos públicos colegiados, o erro mais grave **não é a pontuação ou omissão de termos de apoio**, mas sim a **substituição fonética sutil de números, prazos, deliberações ou termos que invertam a vontade jurídica do colegiado**. Um exemplo emblemático observado no laboratório foi a transcrição de *"iniciar o ano letivo bem nove de fevereiro"* no lugar de *"em nove de fevereiro"*, ou o risco ainda mais perigoso de confundir valores monetários e deliberações (como trocar *"aprovado com ressalvas"* por *"reprovado com ressalvas"*, ou trocar *"trinta de setembro"* por *"oito de setembro"*).

Como a ata de uma sessão plenária constitui **ato administrativo que goza de presunção de legitimidade e veracidade**, uma substituição numérica incorreta ou a falsa atribuição de uma votação unânime vincula orçamentos, contratos de fornecimento e calendários letivos estaduais. Se impressa e publicada no Diário Oficial sem correção, gera nulidade de atos subsequentes, insegurança jurídica e responsabilização funcional do servidor encarregado de lavrá-la (art. 8.4 do material). Por isso, erros de substituição em dispositivos decisórios são de gravidade máxima, superando amplamente meros desvios de prosódia.

---

## 3. Você publicaria o áudio gerado no portal do órgão sem revisão humana? Fundamente a resposta.

**Resposta e Fundamentação Ético-Legal:**

**Não, em hipótese alguma.** A publicação direta de áudio sintetizado por modelos neurais em portal governamental sem revisão humana (*human-in-the-loop*) viola princípios basilares da administração pública e acarreta riscos institucionais severos:

1. **Falhas Silenciosas e Prosódia de Termos Técnicos:** Como demonstrado na Seção 5 da aula, modelos neurais modernos descartam marcações como SSML em silêncio e dependem de interpretação probabilística. Nomes próprios de conselheiros, siglas governamentais (*ex.: SIAFI, TCE-MT, UNEMAT*) e números de processos administrativos podem ser vocalizados com prosódia incorreta, gerando desinformação ao cidadão.
2. **Conformidade com a Lei Brasileira de Inclusão (Lei nº 13.146/2015):** Comunicados de acessibilidade para deficientes visuais exigem clareza absoluta sobre prazos e documentações necessárias. Qualquer alucinação ou omissão fonética exclui justamente a parcela mais vulnerável da população.
3. **Transparência e Identificação de Voz Sintética:** A administração tem o dever legal e ético de informar expressamente ao cidadão que o conteúdo é reproduzido por **voz sintética gerada por Inteligência Artificial**, prevenindo suspeitas de falsidade ideológica ou riscos de clonagem de voz (*voice spoofing*) associados a servidores públicos identificáveis.
4. **Governança da LGPD (Lei nº 13.709/2018):** Quando o áudio contiver dados de reuniões com depoimentos de cidadãos, o tratamento de dados pessoais via APIs internacionais precisa ser previamente avaliado pela Procuradoria Jurídica e pelo Encarregado de Dados (DPO), ponderando o uso de soluções locais de código aberto (*Whisper large-v3 local*) para preservar o sigilo dos registros.

Portanto, a voz sintética deve ser tratada como **ferramenta de apoio e produtividade**, enquanto o ato final de homologação e publicação permanece sob a **responsabilidade indelegável e vigilante do servidor público**.
