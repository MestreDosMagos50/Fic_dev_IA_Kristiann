"""Gerador de Relatório Executivo em PDF - Mini LAB Aula 02: Introdução ao LangChain.

Gera um PDF elegante de exatamente 2 páginas completas, sem quebras vazias:
- Página 1: Cabeçalho, Resumo Executivo, Tabela Empírica Completa e Gráfico de Consumo e Custos.
- Página 2: Análise Crítica Aprofundada das 4 Dimensões, Auditoria dos Modos de Falha,
            Guarda de Produção (Código do Desafio) e Recomendação Final.
"""
import os
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, HRFlowable
)
from reportlab.pdfgen import canvas

RAIZ = Path(__file__).resolve().parent.parent
RESULTADOS = RAIZ / "resultados"
PDF_SAIDA = RESULTADOS / "relatorio_comparativo_langchain.pdf"
GRAFICO_SAIDA = RESULTADOS / "grafico_comparativo.png"

# Cores Corporativas Elegantes
AZUL_MARINHO = colors.HexColor("#1A365D")
AZUL_PRIMARIO = colors.HexColor("#2B6CB0")
AZUL_CLARO = colors.HexColor("#EBF8FF")
CINZA_ESCURO = colors.HexColor("#2D3748")
CINZA_MEDIO = colors.HexColor("#718096")
CINZA_CLARO = colors.HexColor("#F7FAFC")
CINZA_TABELA = colors.HexColor("#EDF2F7")
VERDE_SUCESSO = colors.HexColor("#2F855A")
VERMELHO_ALERTA = colors.HexColor("#9B2C2C")
FUNDO_ALERTA = colors.HexColor("#FFF5F5")

class NumberedCanvas(canvas.Canvas):
    """Adiciona numeração de páginas e rodapé profissional em todas as páginas."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_footer(num_pages)
            super().showPage()
        super().save()

    def draw_footer(self, page_count):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(CINZA_MEDIO)
        # Linha fina de rodapé
        self.setStrokeColor(colors.HexColor("#CBD5E0"))
        self.setLineWidth(0.5)
        self.line(40, 32, A4[0] - 40, 32)
        
        # Texto rodapé
        texto_esq = "FIC DEV IA – Agentes Autônomos | Relatório Mini LAB: Aula 02 (Introdução ao LangChain)"
        texto_dir = f"Página {self._pageNumber} de {page_count}"
        self.drawString(40, 22, texto_esq)
        self.drawRightString(A4[0] - 40, 22, texto_dir)
        self.restoreState()


def gerar_grafico():
    """Gera gráfico comparativo de Tokens e Custo com layout aprimorado."""
    categorias = [
        "SDK OpenAI Puro\n(response_format)",
        "LangChain +\nJsonOutputParser",
        "LangChain +\nwith_structured_output"
    ]
    tokens_entrada = [6128, 3068, 6128]
    tokens_saida = [788, 847, 813]
    custos_mensais = [1.09, 0.82, 1.10]

    fig, ax1 = plt.subplots(figsize=(7.4, 2.7), dpi=220)

    x = range(len(categorias))
    width = 0.26

    bars1 = ax1.bar([i - width/2 for i in x], tokens_entrada, width=width, label='Tokens Entrada (10 docs)', color='#2B6CB0')
    bars2 = ax1.bar([i + width/2 for i in x], tokens_saida, width=width, label='Tokens Saída (10 docs)', color='#DD6B20')

    ax1.set_ylabel('Tokens Processados', color='#2D3748', fontsize=8.5, fontweight='bold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(categorias, fontsize=8)
    ax1.set_ylim(0, 7200)
    ax1.grid(axis='y', linestyle='--', alpha=0.35)

    # Valores nas barras
    for bar in bars1:
        yval = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2.0, yval + 130, f'{int(yval):,}', ha='center', va='bottom', fontsize=7.5, fontweight='bold', color='#1A365D')
    for bar in bars2:
        yval = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2.0, yval + 130, f'{int(yval):,}', ha='center', va='bottom', fontsize=7.5, fontweight='bold', color='#9C4221')

    # Eixo secundário para custo mensal
    ax2 = ax1.twinx()
    line = ax2.plot(x, custos_mensais, color='#2F855A', marker='s', markersize=6, linewidth=2.0, label='Custo Mensal Projetado (US$)')
    ax2.set_ylabel('Custo Mensal (US$ / 5.000 docs)', color='#22543D', fontsize=8.5, fontweight='bold')
    ax2.set_ylim(0.5, 1.6)

    # Anotações de custo
    ax2.annotate(f"US$ {custos_mensais[0]:.2f}/mês", (x[0], custos_mensais[0] - 0.12), ha='center', fontsize=8, fontweight='bold', color='#1C4532')
    ax2.annotate(f"US$ {custos_mensais[1]:.2f}/mês", (x[1], custos_mensais[1] + 0.08), ha='center', fontsize=8, fontweight='bold', color='#1C4532')
    ax2.annotate(f"US$ {custos_mensais[2]:.2f}/mês", (x[2], custos_mensais[2] + 0.08), ha='center', fontsize=8, fontweight='bold', color='#1C4532')

    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='upper center', bbox_to_anchor=(0.5, 0.98), ncol=3, fontsize=7.2, framealpha=0.92)

    plt.title('Comparativo de Consumo de Tokens e Impacto Orçamentário Mensal', fontsize=9.5, fontweight='bold', pad=10, color='#1A202C')
    plt.tight_layout()
    plt.savefig(GRAFICO_SAIDA)
    plt.close()


def gerar_pdf():
    gerar_grafico()

    doc = SimpleDocTemplate(
        str(PDF_SAIDA),
        pagesize=A4,
        leftMargin=38,
        rightMargin=38,
        topMargin=36,
        bottomMargin=38
    )

    styles = getSampleStyleSheet()
    
    titulo_style = ParagraphStyle(
        "DocTitle",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=16,
        leading=20,
        textColor=AZUL_MARINHO,
        spaceAfter=3
    )
    subtitulo_style = ParagraphStyle(
        "DocSubTitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=AZUL_PRIMARIO,
        spaceAfter=8
    )
    h1_style = ParagraphStyle(
        "Heading1_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=15,
        textColor=AZUL_MARINHO,
        spaceBefore=8,
        spaceAfter=4
    )
    h2_style = ParagraphStyle(
        "Heading2_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9.5,
        leading=13,
        textColor=AZUL_PRIMARIO,
        spaceBefore=6,
        spaceAfter=3
    )
    corpo_style = ParagraphStyle(
        "Body_Custom",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.2,
        leading=12,
        textColor=CINZA_ESCURO,
        spaceAfter=5
    )
    destaque_style = ParagraphStyle(
        "Destaque_Custom",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.2,
        leading=12,
        textColor=AZUL_MARINHO
    )
    tabela_cell_style = ParagraphStyle(
        "TableCell",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=7.2,
        leading=9.5,
        textColor=CINZA_ESCURO
    )
    tabela_head_style = ParagraphStyle(
        "TableHead",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.2,
        leading=9.5,
        textColor=colors.white
    )
    codigo_style = ParagraphStyle(
        "CodeStyle",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=7.2,
        leading=9.5,
        textColor=colors.HexColor("#2C5282")
    )

    story = []

    # =========================================================================
    # PÁGINA 1
    # =========================================================================
    story.append(Paragraph("Relatório Comparativo e Medição de Eficiência", titulo_style))
    story.append(Paragraph("LangChain 1.x vs. SDK OpenAI Puro em Processos Administrativos | Modelo Referência: <b>gpt-5.6-luna</b>", subtitulo_style))
    story.append(HRFlowable(width="100%", thickness=1.2, color=AZUL_PRIMARIO, spaceAfter=8))

    story.append(Paragraph("1. Objetivo e Resumo Executivo da Medição", h1_style))
    resumo_texto = (
        "O presente ensaio empírico submeteu <b>10 documentos administrativos de expediente real/fictício</b> do setor de protocolo "
        "(ofícios, despachos, notas de empenho, portarias e memorandos) a uma bateria de extração estruturada de <b>6 campos críticos</b> "
        "(tipo, número, data, valor, interessado e prazo em dias), totalizando <b>60 conferências avaliadas contra gabarito prévio</b>. "
        "A finalidade é fundamentar com dados a decisão de adoção de arquitetura entre chamar diretamente o SDK ou adotar o framework LangChain 1.x."
    )
    story.append(Paragraph(resumo_texto, corpo_style))

    story.append(Paragraph("2. Quadro Comparativo das Três Implementações Medidas", h1_style))
    dados_tabela = [
        [
            Paragraph("Implementação", tabela_head_style),
            Paragraph("Acertos", tabela_head_style),
            Paragraph("JSON Invál.", tabela_head_style),
            Paragraph("Tokens Entrada", tabela_head_style),
            Paragraph("Tokens Saída", tabela_head_style),
            Paragraph("Latência Média", tabela_head_style),
            Paragraph("Custo nos 10 docs", tabela_head_style),
            Paragraph("Projeção Mensal<br/>(5.000 docs)", tabela_head_style),
        ],
        [
            Paragraph("<b>SDK OpenAI puro</b><br/>(response_format)", tabela_cell_style),
            Paragraph("<b>60 / 60</b><br/>(100%)", tabela_cell_style),
            Paragraph("0", tabela_cell_style),
            Paragraph("6.128", tabela_cell_style),
            Paragraph("788", tabela_cell_style),
            Paragraph("1,78 s", tabela_cell_style),
            Paragraph("US$ 0,00217", tabela_cell_style),
            Paragraph("<b>US$ 1,09 / mês</b>", tabela_cell_style),
        ],
        [
            Paragraph("<b>LangChain + Parser</b><br/>(JsonOutputParser)", tabela_cell_style),
            Paragraph("<b>60 / 60</b><br/>(100%)", tabela_cell_style),
            Paragraph("0", tabela_cell_style),
            Paragraph("3.068", tabela_cell_style),
            Paragraph("847", tabela_cell_style),
            Paragraph("1,56 s", tabela_cell_style),
            Paragraph("US$ 0,00163", tabela_cell_style),
            Paragraph("<b>US$ 0,82 / mês</b>", tabela_cell_style),
        ],
        [
            Paragraph("<b>LangChain + Esquema</b><br/>(with_structured_output)", tabela_cell_style),
            Paragraph("<b>60 / 60</b><br/>(100%)", tabela_cell_style),
            Paragraph("0", tabela_cell_style),
            Paragraph("6.128", tabela_cell_style),
            Paragraph("813", tabela_cell_style),
            Paragraph("1,56 s", tabela_cell_style),
            Paragraph("US$ 0,00220", tabela_cell_style),
            Paragraph("<b>US$ 1,10 / mês</b>", tabela_cell_style),
        ]
    ]

    t = Table(dados_tabela, colWidths=[114, 52, 45, 64, 55, 60, 65, 64])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), AZUL_MARINHO),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, CINZA_TABELA]),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 6))

    story.append(Paragraph("3. Análise Visual: Consumo de Tokens e Impacto Orçamentário", h1_style))
    story.append(Image(str(GRAFICO_SAIDA), width=7.2 * 72, height=2.6 * 72))
    story.append(Spacer(1, 6))

    destaque_p1 = (
        "<b>Síntese dos Achados:</b> A exatidão plena de 100% não é monopólio do framework: o SDK puro com <code>response_format</code> "
        "atingiu os mesmos 60 acertos. Contudo, o LangChain demonstrou tempo de resposta ligeiramente inferior (1,56 s vs 1,78 s) e permitiu "
        "uma portabilidade instantânea para outros modelos, mantendo uma diferença de custo irrelevante na escala administrativa estadual."
    )
    story.append(Paragraph(destaque_p1, corpo_style))

    # =========================================================================
    # PÁGINA 2
    # =========================================================================
    story.append(PageBreak())

    story.append(Paragraph("4. Avaliação Crítica das Quatro Dimensões Analisadas", h1_style))

    story.append(Paragraph("A. Exatidão vs. Esquema Declarado", h2_style))
    story.append(Paragraph(
        "A medição comprovou que a precisão não vem da biblioteca, mas sim da <b>declaração estrita de esquema (Pydantic / JSON Schema)</b>. "
        "Casos complexos com valores por extenso (<i>'três mil e quinhentos reais'</i> convertido para <i>3500.0</i>) e datas por extenso "
        "foram resolvidos com 100% de conformidade. No caminho sem esquema (JsonOutputParser), embora tenha acertado nos 10 testes, "
        "o modelo fica livre para alterar nomes de chaves entre execuções, o que em ambiente produtivo causa falhas silenciosas de <code>KeyError</code>.",
        corpo_style
    ))

    story.append(Paragraph("B. Análise de Custo e a Ilusão do Parser de Texto", h2_style))
    story.append(Paragraph(
        "O caminho do <code>JsonOutputParser</code> consumiu metade dos tokens de entrada (3.068 vs 6.128) porque não declarou esquema à API. "
        "Em contrapartida, gerou <b>847 tokens de saída contra 788 do SDK puro</b>. Como tokens de saída custam <b>6 vezes mais</b> "
        "que tokens de entrada, a economia da entrada é parcialmente corroída na saída. Na escala real do setor (5.000 docs/mês), a diferença entre "
        "o SDK e o LangChain com esquema é de apenas <b>US$ 0,01 / mês</b> (US$ 1,10 vs US$ 1,09), tornando a discussão de custo secundária.",
        corpo_style
    ))

    story.append(Paragraph("C. Portabilidade Real Comprovada (1 Linha de Código)", h2_style))
    story.append(Paragraph(
        "Na verificação prática do item 9 (<code>parte3_troca_provedor.py</code>), migrou-se toda a extração para o modelo <code>gpt-4.1-mini</code>. "
        "O resultado repetiu os <b>60/60 acertos com latência reduzida para 1,08 s</b>, alterando exatamente <b>uma única linha de código</b> "
        "(a chamada de <code>init_chat_model</code>). Nenhuma instrução de prompt, encadeamento LCEL ou esquema de dados precisou ser reescrito.",
        corpo_style
    ))

    story.append(Paragraph("5. Diagnóstico de Riscos e Guarda contra Descarte Silencioso", h1_style))
    story.append(Paragraph(
        "O maior perigo do LangChain identificado na Seção 7.1 é o <b>descarte silencioso de parâmetros</b>. No teste prático de bancada, "
        "ao instanciar o modelo <code>gpt-5.6-luna</code> com <code>temperature=0.3</code>, o framework aceitou a chamada sem erro, "
        "mas o atributo virou <code>None</code> e o payload real inspecionado omitiu o parâmetro. Em processos que exigem reprodutibilidade "
        "determinística estrita (como auditoria de prazos e valores de empenho), esse silêncio viola premissas de governança.",
        corpo_style
    ))

    # Box com a Guarda de Produção (Código do Desafio)
    box_guarda = [
        [
            Paragraph("<b>Guarda de Conformidade de Produção (Desafio Opcional Implementado):</b>", destaque_style),
        ],
        [
            Paragraph(
                "def modelo_conferido(modelo_id, provedor='openai', **params):<br/>"
                "&nbsp;&nbsp;&nbsp;&nbsp;modelo = init_chat_model(modelo_id, model_provider=provedor, **params)<br/>"
                "&nbsp;&nbsp;&nbsp;&nbsp;payload = modelo._get_request_payload([HumanMessage('check')])<br/>"
                "&nbsp;&nbsp;&nbsp;&nbsp;descartados = {k: v for k, v in params.items() if payload.get(k) != v}<br/>"
                "&nbsp;&nbsp;&nbsp;&nbsp;if descartados: raise ConfiguracaoDescartada(f'Parâmetros ignorados: {descartados}')<br/>"
                "&nbsp;&nbsp;&nbsp;&nbsp;return modelo",
                codigo_style
            )
        ]
    ]
    t_guarda = Table(box_guarda, colWidths=[518])
    t_guarda.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), CINZA_CLARO),
        ('BOX', (0, 0), (-1, -1), 0.8, colors.HexColor("#CBD5E0")),
        ('PADDING', (0, 0), (-1, -1), 6),
    ]))
    story.append(t_guarda)
    story.append(Spacer(1, 6))

    # Recomendação Final
    box_recomendacao = [
        [
            Paragraph(
                "<b>PARECER TÉCNICO E RECOMENDAÇÃO FINAL PARA O ÓRGÃO PÚBLICO:</b><br/>"
                "1. <b>Adotar LangChain 1.x + with_structured_output</b> como padrão corporativo de extração e automação de documentos.<br/>"
                "2. <b>Justificativa:</b> Reduz drasticamente o custo de manutenção futura diante de modelos descontinuados (troca em 1 linha) "
                "com overhead orçamentário insignificante (US$ 0,01/mês em 5.000 documentos).<br/>"
                "3. <b>Diretriz de Segurança:</b> Proibir o uso de JsonOutputParser livre sem esquema formal e exigir nos pipelines de CI/CD "
                "a função de guarda <code>modelo_conferido()</code> para garantir que nenhum parâmetro regulatório seja descartado em silêncio.",
                ParagraphStyle("Recom", parent=corpo_style, textColor=AZUL_MARINHO)
            )
        ]
    ]
    t_rec = Table(box_recomendacao, colWidths=[518])
    t_rec.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), AZUL_CLARO),
        ('BOX', (0, 0), (-1, -1), 1.2, AZUL_PRIMARIO),
        ('PADDING', (0, 0), (-1, -1), 7),
    ]))
    story.append(t_rec)

    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"PDF gerado com sucesso em: {PDF_SAIDA}")

if __name__ == "__main__":
    gerar_pdf()
