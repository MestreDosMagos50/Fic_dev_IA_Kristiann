# Análise Técnica e Jurídica: Contratação Direta vs. Roteador de Inferência no Setor Público

**Contexto:** Parecer elaborado para subsidiar a decisão de arquitetura e contratação de serviços de Inteligência Artificial Generativa em órgão da Administração Pública brasileira, avaliando os modelos de **Contratação Direta de Provedores** versus **Uso de Roteadores de Inferência**.

---

### Parecer Conclusivo (Parágrafo Argumentativo)

> Sob a perspectiva da Administração Pública brasileira, o órgão **deve optar pela contratação direta de provedores de inferência (ou pela implantação de um roteador privado sob governança e infraestrutura próprias)**, afastando o uso de roteadores comerciais multi-tenant terceirizados. Embora os roteadores apresentem aparente atratividade econômica inicial devido à arbitragem dinâmica de menor custo por token (`:cheapest`), eles impõem grave imprevisibilidade operacional, oscilação de latência e ausência de garantias de disponibilidade (SLA). Mais crítico ainda, sob a ótica da **Lei Geral de Proteção de Dados Pessoais (LGPD - Lei nº 13.709/2018)**, o roteador terceirizado atua como um intermediário que pulveriza as requisições entre dezenas de provedores e data centers globais distintos (como Novita, DeepInfra ou NScale) sem controle estrito do controlador público. Essa volatilidade inviabiliza o **Registro das Operações de Tratamento (Art. 37)**, fragiliza a rastreabilidade exigida no **Relatório de Impacto à Proteção de Dados Pessoais (RIPD)** e afronta as regras de **Transferência Internacional de Dados (Arts. 33 a 36)**, uma vez que o órgão não tem como celebrar acordos bilaterais de processamento de dados (*Data Processing Agreements - DPAs*) nem auditar as salvaguardas de segurança de cada sub-operador efêmero. Dessa forma, a segurança jurídica, a previsibilidade orçamentária por empenho contratual e a conformidade regulatória exigem a contratação formal direta com provedores que garantam contratos com cláusulas de privacidade, residência de dados e responsabilidade civil delimitada.

---

### Quadro Comparativo Multidimensional

| Dimensão de Análise | Contratação Direta (OpenAI, AWS Bedrock, Groq, Azure) | Roteador Comercial de Terceiros (HF Router, OpenRouter) |
| :--- | :--- | :--- |
| **Custo e Faturamento** | Preço fixo por milhão de tokens acordado em contrato. Permite empenho orçamentário prévio e faturamento corporativo formal. | Menor preço unitário pontual via leilão/arbitragem, mas exige cartão pré-pago ou recargas que conflitam com as regras da Lei 14.133/2021. |
| **Previsibilidade e SLA** | Acordo formal de nível de serviço (SLA), latência estável e capacidade reservada (*Provisioned Throughput*). | Imprevisível: latência flutua conforme o backend selecionado; risco de falha súbita por exaustão de cotas de terceiros. |
| **Cadeia de Custódia (LGPD Art. 37)** | Cadeia clara e auditável: Órgão (Controlador) $\rightarrow$ Provedor Contratado (Operador homologado). | Rota fragmentada: Órgão $\rightarrow$ Roteador $\rightarrow$ Provedor dinâmico aleatório, quebrando a rastreabilidade. |
| **Transferência Internacional (LGPD Art. 33)** | Cláusulas contratuais padrão específicas e conhecimento exato do país hospedeiro do cluster computacional. | Impossibilidade de atestar se o dado trafegou por jurisdições sem nível adequado de proteção de dados. |
| **Retenção e Treinamento** | Cláusula contratual expressa de *"Zero Data Retention"* (não retenção de prompts para treino). | Termos de serviço heterogêneos de múltiplos terceiros sobre os quais o órgão não tem ingerência. |
