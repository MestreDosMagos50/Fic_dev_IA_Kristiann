# Instruções do Projeto: Geração Automatizada de Ofícios Oficiais

## Contexto
Este módulo integra o sistema da Secretaria de Administração. Sua responsabilidade é processar requisições de cidadãos registradas em planilha e gerar ofícios formais de resposta individualizados, garantindo conformidade com o padrão de redação oficial da administração pública e segurança jurídica da informação.

## Convenções
- **Idioma e Terminologia:** Todo o texto e comentários devem estar em português culto (padrão formal da administração pública).
- **Estrutura do Documento:** Cada ofício gerado deve conter:
  1. Cabeçalho oficial com identificação da Secretaria e número do ofício no formato `OF-ADMIN-{ano}-{sequencial}`.
  2. Data por extenso.
  3. Vocativo ao cidadão requerente.
  4. Corpo composto por três parágrafos objetivos (recebimento e objeto, encaminhamento do setor, prazo previsto).
  5. Fecho de cortesia formal ("Atenciosamente") e identificação da autoridade expedidora.
- **Extensão:** Máximo de 220 palavras por documento.
- **Nomenclatura de Arquivos:** Os arquivos gerados devem ser salvos na pasta `oficios_gerados/` com o padrão `OF-ADMIN-{numero_processo_limpo}.txt`.

## Comandos
- **Gerar os ofícios:** `python3 gerador_oficios.py`
- **Executar a verificação:** `python3 verificacao.py`

## Restrições
- **Zero Lacunas:** É expressamente proibido gerar qualquer campo entre colchetes (`[...]`). Todos os dados devem ser preenchidos a partir da fonte de dados (`processos_ficticios.csv`).
- **Fidelidade aos Dados:** Não inventar números de processos, prazos, órgãos de destino ou nomes de solicitantes não constantes no arquivo CSV.
- **Preservação de Prazos:** Indicar o prazo sempre em dias úteis, sem calcular datas futuras de calendário (evitando divergência com feriados e pontos facultativos locais).
- **Imutabilidade da Origem:** Não alterar nem sobrescrever o arquivo original `processos_ficticios.csv`.
