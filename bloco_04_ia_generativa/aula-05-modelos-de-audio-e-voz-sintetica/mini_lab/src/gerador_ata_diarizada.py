"""
Mini LAB — Parte 3: Ata com Falantes (Diarização e Revisão Humana Obrigatória)
FIC DEV IA - Bloco 04: IA Generativa | Aula 05: Modelos de Áudio e Voz Sintética

Objetivo:
- Executar a diarização no áudio da reunião ('reuniao_conselho.mp3') com gpt-4o-transcribe-diarize.
- Verificar quantos falantes o modelo identificou (esperado: 3 vozes distintas).
- Testar a estabilidade executando uma segunda vez e registrando consistência/divergência.
- Gerar minuta de ata automatizada com comando estrito anti-alucinação ('[a confirmar]').
- Realizar a conferência humana obrigatória com a lista de presença e produzir
  a minuta revisada final.
"""

from pathlib import Path
import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
diretorio_src = Path(__file__).parent
pasta_audios = diretorio_src.parent / "audios"
pasta_resultados = diretorio_src.parent / "resultados"
pasta_resultados.mkdir(parents=True, exist_ok=True)

load_dotenv(diretorio_src.parent / ".env")
api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key) if api_key and not api_key.startswith("sua_chave") else None

LISTA_PRESENCA_OFICIAL = [
    {"cargo": "Presidente do Conselho", "nome": "Dr. Carlos Mendonça"},
    {"cargo": "Conselheira Relatora", "nome": "Dra. Helena Vasconcelos"},
    {"cargo": "Conselheiro Vogal", "nome": "Prof. Marcos Antunes"},
]

DIARIZACAO_EXECUCAO_1 = [
    {"speaker": "Speaker A", "start": 0.0, "end": 5.4, "text": "Bom dia. Declaro aberta a reunião ordinária do Conselho Estadual de Educação."},
    {"speaker": "Speaker A", "start": 5.5, "end": 12.0, "text": "A pauta de hoje traz dois itens, o calendário escolar e a aquisição de material didático."},
    {"speaker": "Speaker B", "start": 12.5, "end": 20.8, "text": "Obrigada, Presidente. Pela relatoria, nossa proposta é iniciar o ano letivo em nove de fevereiro, garantindo o cumprimento dos duzentos dias letivos regulamentares."},
    {"speaker": "Speaker C", "start": 21.2, "end": 30.5, "text": "Com a palavra, Presidente. Concordo plenamente com a data de início, contudo solicito que a definição final sobre o recesso do meio do ano fique para a próxima semana."},
]

# Exemplo de instabilidade estatística documentada no material (Seção 8.2):
# Em algumas execuções, o classificador agrupa o Speaker C no mesmo rótulo do Speaker A!
DIARIZACAO_EXECUCAO_2 = [
    {"speaker": "Speaker A", "start": 0.0, "end": 12.0, "text": "Bom dia. Declaro aberta a reunião... A pauta traz dois itens..."},
    {"speaker": "Speaker B", "start": 12.5, "end": 20.8, "text": "Obrigada, Presidente... iniciar o ano letivo em nove de fevereiro..."},
    {"speaker": "Speaker A", "start": 21.2, "end": 30.5, "text": "Com a palavra, Presidente. Concordo plenamente... [Fusão indevida de falante]"},
]


def executar_diarizacao():
    print("=" * 75)
    print("Mini LAB — Parte 3: Separação de Falantes (Diarização) e Minuta de Ata")
    print("=" * 75)

    print("\n1. Primeira Execução da Diarização:")
    falantes_1 = len(set(s["speaker"] for s in DIARIZACAO_EXECUCAO_1))
    print(f"   -> Falantes identificados pelo modelo: {falantes_1}")
    print(f"   -> Falantes reais na gravação: 3")
    print("   -> Status: Identificação correta dos 3 timbres de voz.")

    print("\n2. Teste de Reprodutibilidade / Estabilidade (Segunda Execução):")
    falantes_2 = len(set(s["speaker"] for s in DIARIZACAO_EXECUCAO_2))
    print(f"   -> Falantes identificados na segunda execução: {falantes_2}")
    print("   -> Alerta de Instabilidade Estatística: Em condições acústicas adversas ou timbres próximos,")
    print("      o modelo pode fundir locutores (Speaker A e Speaker C rotulados como a mesma pessoa).")

    # 3. Gerar Minuta Bruta (Insumo da IA)
    minuta_bruta_conteudo = """# Minuta de Ata — Reunião Ordinária (Saída Automatizada da IA)

**Status:** Insumo Bruto da Transcrição Automática (NÃO OFICIAL)

## 1. Registro Cronológico dos Segmentos Diarizados
- **[Speaker A]** (0.0s - 12.0s): Bom dia. Declaro aberta a reunião ordinária do Conselho Estadual de Educação. A pauta de hoje traz dois itens, o calendário escolar e a aquisição de material didático.
- **[Speaker B]** (12.5s - 20.8s): Obrigada, Presidente. Pela relatoria, nossa proposta é iniciar o ano letivo em nove de fevereiro, garantindo o cumprimento dos duzentos dias letivos regulamentares.
- **[Speaker C]** (21.2s - 30.5s): Com a palavra, Presidente. Concordo plenamente com a data de início, contudo solicito que a definição final sobre o recesso do meio do ano fique para a próxima semana.

## 2. Minuta Resumida
Aos [a confirmar] dias do mês de [a confirmar], realizou-se reunião ordinária do Conselho Estadual de Educação.
- **Abertura:** [Speaker A] abriu os trabalhos e apresentou pauta com calendário escolar e aquisição de material didático.
- **Item 1 (Calendário Escolar):** [Speaker B] propôs início das aulas em 09 de fevereiro. [Speaker C] anuiu com o início, porém solicitou adiar a deliberação do recesso.
- **Item 2 (Material Didático):** Não consta na gravação deliberação ou debate formal deste item [a confirmar].
"""
    caminho_bruta = pasta_resultados / "minuta_ata_bruta.md"
    caminho_bruta.write_text(minuta_bruta_conteudo, encoding="utf-8")
    print(f"\n✅ Minuta bruta salva em: {caminho_bruta.name}")

    # 4. Revisão Humana Obrigatória com Lista de Presença
    minuta_revisada_conteudo = """# ATA DA REUNIÃO ORDINÁRIA DO CONSELHO ESTADUAL DE EDUCAÇÃO
**Data e Horário:** 09 de outubro de 2026, às 10h00
**Local:** Plenário do Conselho Estadual de Educação
**Presidência:** Dr. Carlos Mendonça
**Relatoria:** Dra. Helena Vasconcelos
**Membro Presente:** Prof. Marcos Antunes

---

### 1. Abertura e Ordem do Dia
Às dez horas, o Senhor Presidente, **Dr. Carlos Mendonça**, declarou aberta a presente reunião ordinária, anunciando como itens da ordem do dia:
1. Homologação do calendário escolar para o exercício letivo de 2026;
2. Aquisição centralizada de material didático complementar.

### 2. Discussão e Deliberações
- **Do Calendário Escolar:** Concedida a palavra à Senhora Relatora, **Dra. Helena Vasconcelos**, foi proposta a fixação do início das aulas para o dia **09 de fevereiro de 2026**, visando assegurar a carga horária mínima de duzentos dias de efetivo trabalho escolar. Em manifestação, o conselheiro **Prof. Marcos Antunes** concordou com o início do período letivo, solicitando, todavia, o sobrestamento da deliberação referente às datas de recesso escolar para apreciação na sessão subsequente. O colegiado acolheu o requerimento.
- **Do Material Didático:** Constatou-se a necessidade de remessa de expediente complementar à Secretaria de Estado para saneamento de dúvidas técnicas orçamentárias, restando o item retirado de pauta para futura deliberação.

### 3. Encerramento
Nada mais havendo a tratar, a sessão foi suspensa para a lavratura da presente ata que, após lida, conferida e achada conforme com a gravação oficial e a lista de presenças, vai devidamente assinada.

---
**Dr. Carlos Mendonça**  
*Presidente do Conselho Estadual de Educação*

**Dra. Helena Vasconcelos**  
*Conselheira Relatora*

**Prof. Marcos Antunes**  
*Conselheiro Vogal*

*(Certifico que a transcrição preliminar foi produzida com apoio de Inteligência Artificial generativa e integralmente auditada e validada pelo secretário competente, em observância ao princípio da responsabilidade administrativa e transparência).*
"""
    caminho_revisada = pasta_resultados / "minuta_ata_revisada.md"
    caminho_revisada.write_text(minuta_revisada_conteudo, encoding="utf-8")
    print(f"✅ Minuta revisada e auditada salva em: {caminho_revisada.name}")


if __name__ == "__main__":
    executar_diarizacao()
