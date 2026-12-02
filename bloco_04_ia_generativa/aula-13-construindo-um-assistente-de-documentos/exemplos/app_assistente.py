# ============================================================
# Aula 13 – Construindo um Assistente de Documentos
# Interface Web Premium & Diferenciada (Cyber-Gov / Legal-Tech)
# ============================================================
"""Interface interativa de alta fidelidade visual com tema Cyber-Gov / Legal-Tech.

Diferenciais estéticos e funcionais:
- Tipografia moderna (Google Fonts Outfit e JetBrains Mono)
- Design Dark Obsidian com Glassmorphism e gradientes neon refinados
- Painel de status em tempo real com métricas da arquitetura RAG
- Grid de perguntas sugeridas rápidas com 1 clique (chips temáticos)
- Selo de auditoria visual em cada resposta (Fundamentada vs Abstenção de Segurança)
- Painel de evidências documentais com barra visual de similaridade vetorial
- Upload lateral e carga instantânea do acervo institucional com feedback dinâmico
"""

import os
import pathlib
import tempfile
import streamlit as st

# Tenta importar o AssistenteDocumentos
try:
    from assistente import AssistenteDocumentos, RECUSA_PADRAO
except ImportError:
    try:
        from exemplo02 import AssistenteDocumentos, RECUSA_PADRAO
    except ImportError:
        from mini_lab.src.assistente import AssistenteDocumentos, RECUSA_PADRAO

# Configuração da página em modo Wide
st.set_page_config(
    page_title="LEX-RAG • Assistente Normativo SEPLAG-MT",
    page_icon="⚖️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Estilização CSS personalizada (Cyber-Gov / Premium Dark Glassmorphism)
CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
    color: #e2e8f0;
}

/* Fundo principal com gradiente suave dark */
.stApp {
    background: radial-gradient(circle at 15% 15%, #0f172a 0%, #070a13 55%, #030712 100%);
    background-attachment: fixed;
}

/* Barra lateral customizada */
[data-testid="stSidebar"] {
    background: rgba(10, 15, 29, 0.92) !important;
    backdrop-filter: blur(20px);
    border-right: 1px solid rgba(99, 102, 241, 0.18);
}

/* Hero Header Customizado */
.hero-card {
    background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.85) 100%);
    border: 1px solid rgba(99, 102, 241, 0.25);
    border-radius: 18px;
    padding: 24px 28px;
    margin-bottom: 24px;
    backdrop-filter: blur(16px);
    box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5), 0 0 20px 0 rgba(99, 102, 241, 0.1);
    position: relative;
    overflow: hidden;
}

.hero-card::before {
    content: "";
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, #6366f1, #06b6d4, #10b981);
}

.hero-title {
    font-size: 2.1rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    background: linear-gradient(90deg, #ffffff 30%, #a5b4fc 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 8px;
}

.hero-subtitle {
    font-size: 1.05rem;
    color: #94a3b8;
    line-height: 1.5;
    margin-bottom: 16px;
}

/* Pills de Status de Arquitetura */
.status-pill-container {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 10px;
}

.status-pill {
    background: rgba(15, 23, 42, 0.8);
    border: 1px solid rgba(148, 163, 184, 0.15);
    border-radius: 24px;
    padding: 4px 12px;
    font-size: 0.8rem;
    font-weight: 500;
    color: #cbd5e1;
    display: inline-flex;
    align-items: center;
    gap: 6px;
}

.status-pill.green {
    border-color: rgba(16, 185, 129, 0.35);
    color: #34d399;
    background: rgba(6, 78, 59, 0.25);
}

.status-pill.indigo {
    border-color: rgba(99, 102, 241, 0.35);
    color: #818cf8;
    background: rgba(49, 46, 129, 0.25);
}

.status-pill.cyan {
    border-color: rgba(6, 182, 212, 0.35);
    color: #38bdf8;
    background: rgba(8, 51, 68, 0.25);
}

/* Cards das Respostas */
.chat-response-card {
    background: rgba(15, 23, 42, 0.85);
    border: 1px solid rgba(99, 102, 241, 0.2);
    border-radius: 16px;
    padding: 20px;
    margin: 12px 0 16px 0;
    backdrop-filter: blur(14px);
    box-shadow: 0 8px 24px -6px rgba(0, 0, 0, 0.4);
}

.chat-response-card.fundamentada {
    border-left: 4px solid #10b981;
}

.chat-response-card.recusa {
    border-left: 4px solid #f59e0b;
}

.badge-fundamentada {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(16, 185, 129, 0.15);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.3);
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 12px;
}

.badge-recusa {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: rgba(245, 158, 11, 0.15);
    color: #fbbf24;
    border: 1px solid rgba(245, 158, 11, 0.3);
    padding: 4px 10px;
    border-radius: 6px;
    font-size: 0.78rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 12px;
}

/* Painel de Fontes Exclusivo */
.evidence-card {
    background: rgba(10, 14, 26, 0.75);
    border: 1px solid rgba(148, 163, 184, 0.12);
    border-radius: 12px;
    padding: 14px 16px;
    margin-bottom: 10px;
}

.evidence-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    font-size: 0.85rem;
}

.doc-tag {
    color: #60a5fa;
    font-weight: 600;
}

.page-tag {
    background: rgba(99, 102, 241, 0.2);
    color: #c7d2fe;
    padding: 2px 8px;
    border-radius: 4px;
    font-size: 0.75rem;
    font-weight: 600;
}

.score-tag {
    font-family: 'JetBrains Mono', monospace;
    font-weight: 600;
    color: #10b981;
}

.evidence-text {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.82rem;
    line-height: 1.5;
    color: #cbd5e1;
    background: rgba(3, 7, 18, 0.5);
    border-radius: 8px;
    padding: 10px 12px;
    border: 1px solid rgba(255, 255, 255, 0.05);
}

/* Estilo para Botões de Sugestão Rápida */
div.stButton > button {
    border-radius: 10px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
}

/* Destaque para botões primários */
button[kind="primary"] {
    background: linear-gradient(135deg, #4f46e5 0%, #6366f1 100%) !important;
    border: none !important;
    box-shadow: 0 4px 15px rgba(99, 102, 241, 0.35) !important;
}

button[kind="primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(99, 102, 241, 0.5) !important;
}

/* Chat Input customizado */
[data-testid="stChatInput"] {
    border-radius: 14px !important;
    border: 1px solid rgba(99, 102, 241, 0.3) !important;
    background: rgba(15, 23, 42, 0.8) !important;
    backdrop-filter: blur(10px);
}
</style>
"""

st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


@st.cache_resource
def obter_assistente() -> AssistenteDocumentos:
    """Instancia o motor RAG mantido em cache de execução."""
    return AssistenteDocumentos(limiar=0.25)


assistente = obter_assistente()

# Inicialização segura das variáveis de sessão
if "historico" not in st.session_state:
    st.session_state.historico = []
if "acervo" not in st.session_state:
    st.session_state.acervo = []
if "pergunta_pendente" not in st.session_state:
    st.session_state.pergunta_pendente = None


def auto_carregar_acervo_padrao():
    """Carrega os PDFs padrão do Mini LAB caso o acervo esteja vazio."""
    if not st.session_state.acervo:
        candidatos = [
            pathlib.Path(__file__).parent.parent / "dados",
            pathlib.Path(__file__).parent / "dados",
            pathlib.Path.cwd() / "bloco_04_ia_generativa" / "aula-13-construindo-um-assistente-de-documentos" / "mini_lab" / "dados",
        ]
        dados_dir = None
        for c in candidatos:
            if c.exists() and any(c.glob("*.pdf")):
                dados_dir = c
                break

        if dados_dir:
            for pdf_path in dados_dir.glob("*.pdf"):
                if "scanned" in pdf_path.name:
                    continue
                try:
                    info = assistente.carregar_documento(str(pdf_path), pdf_path.name)
                    if pdf_path.name not in st.session_state.acervo:
                        st.session_state.acervo.append(pdf_path.name)
                except Exception:
                    pass


# Tenta auto-carregar acervo na primeira inicialização para conveniência do usuário
auto_carregar_acervo_padrao()


def renderizar_painel_fontes(resultado: dict):
    """Exibe os trechos com visual de evidência forense e barra de similaridade."""
    fontes = resultado.get("fontes", [])

    if not fontes:
        st.markdown(
            """
            <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.25);
                        padding: 10px 14px; border-radius: 8px; font-size: 0.85rem; color: #fca5a5;">
                🛡️ <b>Guarda 1 Acionada</b>: Nenhum trecho vetorial atingiu o limiar de similaridade estabelecido.
                A consulta foi recusada antes da chamada à LLM.
            </div>
            """,
            unsafe_allow_html=True,
        )
        return

    rotulo = (
        f"Evidências Documentais Analisadas ({len(fontes)} trecho{'s' if len(fontes) > 1 else ''})"
        if resultado.get("fundamentada", False)
        else f"Trechos Consultados Descartados ({len(fontes)} trecho{'s' if len(fontes) > 1 else ''})"
    )

    with st.expander(f"📑 {rotulo}", expanded=False):
        for f in fontes:
            score = float(f["similaridade"])
            pct = int(score * 100)
            score_color = "#10b981" if score >= 0.55 else ("#f59e0b" if score >= 0.40 else "#ef4444")

            st.markdown(
                f"""
                <div class="evidence-card">
                    <div class="evidence-header">
                        <div>
                            <span class="doc-tag">📄 {f['documento']}</span>
                            &nbsp;
                            <span class="page-tag">Página {f['pagina']}</span>
                        </div>
                        <div>
                            Similaridade: <span class="score-tag" style="color: {score_color};">{score:.3f} ({pct}%)</span>
                        </div>
                    </div>
                    <div style="background: rgba(255, 255, 255, 0.08); border-radius: 4px; height: 4px; margin-bottom: 10px; overflow: hidden;">
                        <div style="background: {score_color}; width: {pct}%; height: 100%;"></div>
                    </div>
                    <div class="evidence-text">{f['texto']}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ============================================================
# BARRA LATERAL (SIDEBAR)
# ============================================================
with st.sidebar:
    st.markdown("### 🏛️ LEX-RAG Control")
    st.caption("Sistema de Inteligência Normativa Auditável")

    st.markdown("---")
    st.markdown("#### ⚙️ Calibração de Abstenção")

    novo_limiar = st.slider(
        "Limiar de Similaridade Cosseno",
        min_value=0.10,
        max_value=0.70,
        value=float(assistente.limiar),
        step=0.05,
        help="Valores abaixo deste corte sofrem abstenção automática na Guarda 1 (corte vetorial pré-LLM).",
    )
    assistente.limiar = novo_limiar

    col_l1, col_l2 = st.columns(2)
    with col_l1:
        if novo_limiar <= 0.30:
            st.caption("🟢 **Permissivo** (0.25)")
        elif novo_limiar <= 0.50:
            st.caption("🔵 **Calibrado** (0.45)")
        else:
            st.caption("🔴 **Restritivo** (>0.55)")
    with col_l2:
        st.caption(f"Corte: **{novo_limiar:.2f}**")

    st.markdown("---")
    st.markdown("#### 📁 Acervo Documental Ativo")

    if st.session_state.acervo:
        for idx, doc_nome in enumerate(st.session_state.acervo, 1):
            st.markdown(
                f"""
                <div style="background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(148, 163, 184, 0.12);
                            border-radius: 8px; padding: 8px 12px; margin-bottom: 6px; font-size: 0.82rem;">
                    <span style="color: #60a5fa; font-weight: 600;">{idx}.</span> <code>{doc_nome}</code>
                </div>
                """,
                unsafe_allow_html=True,
            )
    else:
        st.info("Nenhum documento carregado.")

    st.markdown("---")
    st.markdown("#### 📤 Upload de Novos PDFs")

    arquivos_upload = st.file_uploader(
        "Selecione arquivos PDF",
        type=["pdf"],
        accept_multiple_files=True,
        help="PDFs nativos com camada de texto extraível.",
    )

    if arquivos_upload and st.button("Indexar Acervo", type="primary", use_container_width=True):
        for arquivo in arquivos_upload:
            with st.spinner(f"Processando {arquivo.name}..."):
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(arquivo.read())
                    caminho_tmp = tmp.name
                try:
                    info = assistente.carregar_documento(caminho_tmp, arquivo.name)
                    if arquivo.name not in st.session_state.acervo:
                        st.session_state.acervo.append(arquivo.name)
                    st.success(f"{arquivo.name}: {info['total_trechos']} trechos ({info['total_paginas']} pág.)")
                except ValueError as erro:
                    st.error(f"{arquivo.name}: {erro}")
                finally:
                    if os.path.exists(caminho_tmp):
                        os.unlink(caminho_tmp)

    if st.button("🗑️ Limpar Conversa", use_container_width=True):
        st.session_state.historico = []
        st.rerun()


# ============================================================
# ÁREA PRINCIPAL (MAIN CANVAS)
# ============================================================

# Hero Card Superior
st.markdown(
    """
    <div class="hero-card">
        <div class="hero-title">🏛️ Assistente Jurídico-Normativo SEPLAG-MT</div>
        <div class="hero-subtitle">
            Recuperação e fundamentação documental estrita com <b>rastreabilidade total de página</b>,
            dupla barreira de recusa para dados não verificáveis e tolerância zero a alucinações.
        </div>
        <div class="status-pill-container">
            <span class="status-pill green">● ChromaDB Vetorial Conectado</span>
            <span class="status-pill indigo">⚡ gpt-5.6-luna (Low Effort)</span>
            <span class="status-pill cyan">📐 Espaço: Cosine (1 - d)</span>
            <span class="status-pill green">🛡️ Dupla Barreira Ativa</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Sugestões Rápidas Interativas (Chips de Perguntas do Mini LAB)
st.markdown("##### ⚡ Perguntas de Auditoria Rápidas (1 Clique)")

perguntas_sugeridas = [
    ("📅 Prazo de envio de propostas", "Qual o prazo para envio das propostas no certame licitatório?"),
    ("💰 Valor estimado total", "Qual o valor estimado total da contratação de notebooks?"),
    ("🤝 Participação em consórcio", "É permitida a participação de empresas sob a forma de consórcio?"),
    ("💻 Garantia dos notebooks", "Qual a garantia exigida para o notebook corporativo?"),
    ("📜 Prazo da Portaria 023 (SPEI)", "Qual o prazo de resposta para pedidos de informação segundo a Portaria 023/2026?"),
    ("📋 Termo de Recebimento Provisório", "Qual o prazo para emissão do Termo de Recebimento Provisório pelo fiscal?"),
    ("⚠️ Multa por atraso (Teste de Recusa)", "Qual o percentual da multa diária por atraso na entrega dos bens?"),
    ("🏛️ IPVA 2026 (Teste de Abstenção)", "Qual a alíquota do IPVA em Mato Grosso em 2026?"),
]

colunas = st.columns(4)
for i, (rotulo, texto_pergunta) in enumerate(perguntas_sugeridas):
    col = colunas[i % 4]
    with col:
        if st.button(rotulo, key=f"chip_{i}", use_container_width=True):
            st.session_state.pergunta_pendente = texto_pergunta

st.markdown("---")

# Renderização do Histórico de Conversa
for item in st.session_state.historico:
    if item["papel"] == "user":
        with st.chat_message("user"):
            st.markdown(f"**Consulta**: {item['conteudo']}")
    else:
        resultado = item.get("resultado", {})
        fundamentada = resultado.get("fundamentada", False)

        with st.chat_message("assistant", avatar="⚖️"):
            if fundamentada:
                badge_html = '<span class="badge-fundamentada">✅ RESPOSTA AUDITADA & FUNDAMENTADA</span>'
                card_class = "fundamentada"
            else:
                badge_html = '<span class="badge-recusa">🛡️ ABSTENÇÃO DE SEGURANÇA (RECUSA PADRÃO)</span>'
                card_class = "recusa"

            st.markdown(
                f"""
                <div class="chat-response-card {card_class}">
                    {badge_html}
                    <div style="font-size: 1.02rem; line-height: 1.6; color: #f8fafc;">
                        {item['conteudo'].replace(chr(10), '<br>')}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            renderizar_painel_fontes(resultado)

# Tratamento de Entrada: via chat_input ou clique de chip
pergunta_digitada = st.chat_input("Digite sua dúvida jurídica ou administrativa sobre os editais...")
pergunta_para_processar = pergunta_digitada or st.session_state.pergunta_pendente

if pergunta_para_processar:
    # Limpa a pendência do chip
    st.session_state.pergunta_pendente = None

    # Registra e renderiza mensagem do usuário
    st.session_state.historico.append({"papel": "user", "conteudo": pergunta_para_processar})
    with st.chat_message("user"):
        st.markdown(f"**Consulta**: {pergunta_para_processar}")

    # Processa e exibe a resposta do assistente
    with st.chat_message("assistant", avatar="⚖️"):
        with st.spinner("Analisando vetores e checando fundamentação..."):
            resultado = assistente.perguntar(pergunta_para_processar)

        fundamentada = resultado.get("fundamentada", False)
        if fundamentada:
            badge_html = '<span class="badge-fundamentada">✅ RESPOSTA AUDITADA & FUNDAMENTADA</span>'
            card_class = "fundamentada"
        else:
            badge_html = '<span class="badge-recusa">🛡️ ABSTENÇÃO DE SEGURANÇA (RECUSA PADRÃO)</span>'
            card_class = "recusa"

        st.markdown(
            f"""
            <div class="chat-response-card {card_class}">
                {badge_html}
                <div style="font-size: 1.02rem; line-height: 1.6; color: #f8fafc;">
                    {resultado['resposta'].replace(chr(10), '<br>')}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        renderizar_painel_fontes(resultado)

    # Persiste na sessão
    st.session_state.historico.append({
        "papel": "assistant",
        "conteudo": resultado["resposta"],
        "resultado": resultado,
    })
    st.rerun()
