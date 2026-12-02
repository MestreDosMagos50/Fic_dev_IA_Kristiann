# Parecer de Governança, Conformidade com a LGPD e Arquitetura de Extração

> **Módulo:** Bloco 04 — Inteligência Artificial Generativa  
> **Aula 08:** Extração de Informações e Saída Estruturada  
> **Órgão:** Secretaria de Estado de Educação (SEDUC-MT) / Fundo Estadual de Educação

---

## 1. Contextualização Regulatória

A modernização dos fluxos administrativos da Secretaria de Estado de Educação envolve o processamento massivo de **Notas de Empenho, Notas Fiscais e Requerimentos de Servidores**. Esses documentos contêm dados regulados pela **Lei Geral de Proteção de Dados Pessoais (LGPD — Lei nº 13.709/2018)**:
* **Dados Pessoais Comuns:** Nome completo de servidores, matrícula funcional, CPF de responsáveis técnicos, e-mails e telefones de contato;
* **Dados Pessoais Sensíveis:** Em requerimentos de licença médica/saúde, descrições clínicas, laudos e atestados que exigem proteção especialíssima (Art. 11 da LGPD).

A submissão direta desses documentos a provedores comerciais de Large Language Models com servidores no exterior caracteriza **Transferência Internacional de Dados Pessoais** (Art. 33 da LGPD).

---

## 2. As Duas Camadas de Defesa no Pipeline

Para atender simultaneamente à eficiência administrativa e à segurança jurídica, a arquitetura implantada baseia-se em **duas camadas distintas de defesa**:

```
[ Documento Administrativo ]
             │
             ▼
┌────────────────────────────────────────────────────────┐
│ 1. CAMADA DE SANITIZAÇÃO E MINIMIZAÇÃO (LGPD)          │
│ - Mascaramento local de CPF e nomes não-essenciais      │
│ - Envio estrito apenas dos dados fiscais e contábeis   │
└────────────────────────────┬───────────────────────────┘
                             │
                             ▼
┌────────────────────────────────────────────────────────┐
│ 2. CAMADA 1: GARANTIA DE ESQUEMA (API / Pydantic)      │
│ - Structured Outputs com JSON Schema Estrito           │
│ - additionalProperties: false                          │
│ - Tipos primitivos, Listas e Enums (Literal) validados │
│ - Verificação obrigatória de refusal e finish_reason   │
└────────────────────────────┬───────────────────────────┘
                             │
                             ▼
┌────────────────────────────────────────────────────────┐
│ 3. CAMADA 2: CONFERÊNCIA DETERMINÍSTICA DE DOMÍNIO     │
│ - Algoritmo Módulo 11 da Receita Federal (CNPJ/CPF)    │
│ - Validação cronológica DD/MM/AAAA                     │
│ - Consistência contábil: Qtd * Unit == Total Item      │
│ - Fechamento contábil: Soma dos Itens == Total Nota    │
│ - Limites de compras diretas da Lei nº 14.133/2021     │
└────────────────────────────┬───────────────────────────┘
                             │
                             ▼
                  [ Decisão da Auditoria ]
                   /                  \
         (0 Alertas)                 (>= 1 Alerta)
              │                            │
              ▼                            ▼
      [ APROVADO: SIAFIC ]      [ RETIDO: Mesa Humana ]
```

---

## 3. Diretrizes de Operação em Lote (*Batch Processing*)

1. **Isolamento Estrito de Exceções:** Conforme implementado em `src/extrator_conferente.py`, qualquer falha (seja de conexão de rede, recusa do modelo ou dado corrompido) deve ser capturada no escopo do documento específico, registrando a ocorrência no JSON sem derrubar os demais itens do lote.
2. **Eliminação do Erro Silencioso:** Sistemas que apenas verificam `response.status_code == 200` sofrem do problema da resposta vazia. O pipeline deve verificar compulsoriamente:
   ```python
   if escolha.message.refusal:
       # Registra recusa formal de moderação/segurança
   if escolha.finish_reason != "stop":
       # Registra truncamento por estouro de cota de tokens
   ```
3. **Padrão Human-in-the-Loop Dirigido:** Documentos categorizados como `APROVADO` seguem para liquidação automática no sistema contábil estadual (SIAFIC); documentos com a situação `RETIDO` são direcionados automaticamente para a fila de conferência manual de um auditor, acompanhados da lista descritiva dos alertas identificados.
