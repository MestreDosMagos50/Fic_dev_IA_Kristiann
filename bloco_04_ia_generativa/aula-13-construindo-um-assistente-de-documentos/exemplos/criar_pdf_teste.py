# ============================================================
# Aula 13 – Construindo um Assistente de Documentos
# Script de Geração de Acervo em PDF para Mini LAB e Exemplos
# ============================================================
"""Gera os documentos em PDF utilizados na aula e na bateria de testes:
1. edital_pregao_014_2026.pdf (Edital de notebooks e informática - 3 páginas)
2. portaria_normativa_023_2026.pdf (Portaria de gestão documental e prazos - 2 páginas)
3. manual_fiscalizacao_005_2026.pdf (Manual de procedimentos de fiscalização contratual - 2 páginas)
4. oficio_digitalizado_legado_scanned.pdf (Documento escaneado em imagem sem camada de texto - 1 página)
"""

import pathlib
import pymupdf


def criar_edital_014(caminho: str):
    doc = pymupdf.open()

    # Página 1
    p1 = doc.new_page(width=595, height=842)
    texto_p1 = (
        "GOVERNO DO ESTADO DE MATO GROSSO\n"
        "SECRETARIA DE ESTADO DE PLANEJAMENTO E GESTÃO - SEPLAG-MT\n\n"
        "EDITAL DE PREGÃO ELETRÔNICO Nº 014/2026\n"
        "PROCESSO ADMINISTRATIVO Nº 2026.10.014-SEPLAG\n"
        "TIPO: MENOR PREÇO POR ITEM\n\n"
        "CAPÍTULO I - DO OBJETO E PRAZOS\n\n"
        "Art. 1º - O presente certame licitatório tem por objeto a contratação de empresa especializada "
        "para fornecimento de notebooks corporativos e estações de trabalho de alto desempenho para "
        "modernização do parque tecnológico da SEPLAG-MT, conforme especificações deste edital e anexos.\n\n"
        "Art. 2º - O valor estimado total da contratação é de R$ 450.000,00 (quatrocentos e cinquenta mil reais), "
        "apurado mediante ampla pesquisa de preços de mercado juntada aos autos processuais.\n\n"
        "Art. 3º - O prazo para envio das propostas é de até 30 (trinta) dias corridos contados da publicação "
        "do edital no Diário Oficial do Estado.\n\n"
        "Art. 4º - O prazo de vigência da contratação será de 12 (doze) meses contados da data de homologação, "
        "podendo ser prorrogado nos estritos termos da Lei Federal nº 14.133/2021."
    )
    p1.insert_textbox(pymupdf.Rect(50, 60, 545, 780), texto_p1, fontsize=11, fontname="helv")

    # Página 2
    p2 = doc.new_page(width=595, height=842)
    texto_p2 = (
        "CAPÍTULO II - DA HABILITAÇÃO E PARTICIPAÇÃO\n\n"
        "Art. 5º - Para fins de habilitação técnica e econômico-financeira, as licitantes deverão comprovar patrimônio "
        "líquido ou capital social mínimo não inferior a R$ 50.000,00 (cinquenta mil reais), mediante apresentação do balanço "
        "patrimonial do último exercício social registrado na Junta Comercial.\n\n"
        "Art. 6º - É expressamente vedada a participação de empresas sob a forma de consórcio no presente certame "
        "licitatório, dada a ampla competitividade do mercado e a padronização dos bens pretendidos.\n\n"
        "Art. 7º - Para fins de qualificação técnica, exige-se a apresentação de no mínimo um atestado de capacidade técnica "
        "emitido por pessoa jurídica de direito público ou privado que comprove o fornecimento prévio e satisfatório de no "
        "mínimo 50% dos quantitativos de equipamentos similares aos previstos neste certame.\n\n"
        "Art. 8º - As licitantes deverão apresentar declaração formal de atendimento às diretrizes socioambientais e "
        "logística reversa para descarte ecologicamente adequado de embalagens e baterias obsoletas."
    )
    p2.insert_textbox(pymupdf.Rect(50, 60, 545, 780), texto_p2, fontsize=11, fontname="helv")

    # Página 3
    p3 = doc.new_page(width=595, height=842)
    texto_p3 = (
        "CAPÍTULO III - DAS ESPECIFICAÇÕES TÉCNICAS E GARANTIA\n\n"
        "Art. 9º - Os equipamentos fornecidos deverão ser novos, sem uso prévio, de primeiro escalão de fabricação. "
        "A garantia exigida para o notebook corporativo é de 36 (trinta e seis) meses com assistência técnica on-site "
        "em território mato-grossense, sem qualquer custo adicional para a administração.\n\n"
        "Art. 10 - O tempo máximo para atendimento de primeiro nível a chamados técnicos de garantia e reposição de peças "
        "será de 48 (quarenta e oito) horas a contar da notificação formal pelo setor de suporte.\n\n"
        "Art. 11 - A entrega total dos notebooks e estações deverá ser efetuada no Almoxarifado Central da SEPLAG em Cuiabá "
        "no prazo máximo e improrrogável de 45 (quarenta e cinco) dias úteis após a emissão da Ordem de Fornecimento."
    )
    p3.insert_textbox(pymupdf.Rect(50, 60, 545, 780), texto_p3, fontsize=11, fontname="helv")

    doc.save(caminho)
    doc.close()
    print(f"Gerado: {caminho} (3 páginas)")


def criar_portaria_023(caminho: str):
    doc = pymupdf.open()

    # Página 1
    p1 = doc.new_page(width=595, height=842)
    texto_p1 = (
        "ESTADO DE MATO GROSSO\n"
        "SECRETARIA DE ESTADO DE PLANEJAMENTO E GESTÃO - SEPLAG-MT\n\n"
        "PORTARIA NORMATIVA SEPLAG Nº 023/2026\n"
        "ESTABELECE DIRETRIZES PARA GESTÃO DOCUMENTAL E PROTOCOLO ELETRÔNICO INTEGRADO\n\n"
        "O Secretário de Estado de Planejamento e Gestão, no uso de suas atribuições legais, resolve:\n\n"
        "CAPÍTULO I - DAS DISPOSIÇÕES GERAIS E PRAZOS\n\n"
        "Art. 1º - Todos os documentos administrativos e processos licitatórios no âmbito da SEPLAG-MT tramitarão "
        "obrigatoriamente pelo Sistema de Protocolo Eletrônico Integrado (SPEI).\n\n"
        "Art. 2º - O prazo de resposta para pedidos de informação formulados por cidadãos ou órgãos de controle "
        "externo fica fixado em 20 (vinte) dias corridos, contados a partir da data do registro no protocolo geral.\n\n"
        "Art. 3º - A autuação de novos processos é de responsabilidade imediata da Unidade Setorial de Protocolo, "
        "devendo conter a classificação por assunto e nível de confidencialidade regulamentar."
    )
    p1.insert_textbox(pymupdf.Rect(50, 60, 545, 780), texto_p1, fontsize=11, fontname="helv")

    # Página 2
    p2 = doc.new_page(width=595, height=842)
    texto_p2 = (
        "CAPÍTULO II - DA AVALIAÇÃO E DESCARTE DE DOCUMENTOS\n\n"
        "Art. 4º - A autoridade competente para autorizar o descarte de documentos arquivísticos e processos findos "
        "é exclusivamente a Comissão Permanente de Avaliação de Documentos (CPAD), após cumprimento dos prazos "
        "da Tabela de Temporalidade Oficial do Estado de Mato Grosso.\n\n"
        "Art. 5º - Nenhum documento com dados pessoais protegidos pela Lei Geral de Proteção de Dados (LGPD) poderá "
        "ser descartado sem o devido processo de anonimização ou fragmentação mecânica/digital certificada.\n\n"
        "Art. 6º - Esta Portaria entra em vigor na data de sua publicação, revogando as disposições em contrário."
    )
    p2.insert_textbox(pymupdf.Rect(50, 60, 545, 780), texto_p2, fontsize=11, fontname="helv")

    doc.save(caminho)
    doc.close()
    print(f"Gerado: {caminho} (2 páginas)")


def criar_manual_fiscalizacao(caminho: str):
    doc = pymupdf.open()

    # Página 1
    p1 = doc.new_page(width=595, height=842)
    texto_p1 = (
        "GOVERNO DO ESTADO DE MATO GROSSO\n"
        "SEPLAG-MT - MANUAL DE PROCEDIMENTOS DE FISCALIZAÇÃO CONTRATUAL\n"
        "CÓDIGO OPERACIONAL: MP-TIC-005/2026\n\n"
        "SEÇÃO 1 - DO RECEBIMENTO DE BENS E SERVIÇOS DE TI\n\n"
        "1.1. O fiscal técnico do contrato é o servidor designado formalmente pela portaria da autoridade competente para "
        "acompanhar a conformidade das entregas de tecnologia da informação.\n\n"
        "1.2. O prazo para emissão do Termo de Recebimento Provisório pelo fiscal do contrato é de até 15 (quinze) dias "
        "úteis após a entrega física dos bens no almoxarifado ou instalação dos equipamentos.\n\n"
        "1.3. Durante o período de recebimento provisório, serão realizados os testes de conformidade, homologação técnica "
        "e verificação dos números de série e certificados de garantia."
    )
    p1.insert_textbox(pymupdf.Rect(50, 60, 545, 780), texto_p1, fontsize=11, fontname="helv")

    # Página 2
    p2 = doc.new_page(width=595, height=842)
    texto_p2 = (
        "SEÇÃO 2 - DO RECEBIMENTO DEFINITIVO E SANÇÕES ADMINISTRATIVAS\n\n"
        "2.1. O Termo de Recebimento Definitivo será assinado conjuntamente pelo fiscal e pelo gestor do contrato em até "
        "10 (dez) dias úteis após a emissão do recebimento provisório e ateste da regularidade fiscal da contratada.\n\n"
        "2.2. Em caso de constatação de vício ou defeito em equipamentos, a contratada terá o prazo improrrogável de "
        "5 (cinco) dias úteis para apresentar defesa prévia ou realizar a substituição integral do bem avariado.\n\n"
        "2.3. A inexecução total ou parcial ensejará a instauração de Processo Administrativo Sancionatório."
    )
    p2.insert_textbox(pymupdf.Rect(50, 60, 545, 780), texto_p2, fontsize=11, fontname="helv")

    doc.save(caminho)
    doc.close()
    print(f"Gerado: {caminho} (2 páginas)")


def criar_pdf_digitalizado(caminho: str):
    """Cria um PDF digitalizado baseado em imagem pura, sem texto extraível (simula escaneamento sem OCR)."""
    doc = pymupdf.open()
    p = doc.new_page(width=595, height=842)

    # Cria um pixmap desenhado com carimbos simulando folha escaneada
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 595, 842), 0)
    pix.clear_with(245)  # Fundo levemente acinzentado/amarelado de papel
    p.insert_image(pymupdf.Rect(0, 0, 595, 842), pixmap=pix)

    doc.save(caminho)
    doc.close()
    print(f"Gerado: {caminho} (1 página imagem pura - requer OCR)")


def gerar_tudo():
    destinos = [
        pathlib.Path(__file__).parent / "edital_exemplo.pdf",
        pathlib.Path(__file__).parent.parent / "arquivos" / "aula13" / "edital_exemplo.pdf",
        pathlib.Path(__file__).parent.parent / "mini_lab" / "dados" / "edital_pregao_014_2026.pdf",
    ]

    for d in destinos:
        d.parent.mkdir(parents=True, exist_ok=True)
        criar_edital_014(str(d))

    dados_dir = pathlib.Path(__file__).parent.parent / "mini_lab" / "dados"
    criar_portaria_023(str(dados_dir / "portaria_normativa_023_2026.pdf"))
    criar_manual_fiscalizacao(str(dados_dir / "manual_fiscalizacao_005_2026.pdf"))
    criar_pdf_digitalizado(str(dados_dir / "oficio_digitalizado_legado_scanned.pdf"))


if __name__ == "__main__":
    gerar_tudo()
