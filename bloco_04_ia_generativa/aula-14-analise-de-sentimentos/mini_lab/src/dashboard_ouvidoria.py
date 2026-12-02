# ============================================================
# Aula 14 – Análise de Sentimentos
# Módulo: IA Generativa | Curso: Formação em IA – UNEMAT/RISC
# Dashboard Streamlit: Painel Executivo da Ouvidoria Geral do Estado
# ============================================================

import os
import pandas as pd
import streamlit as st

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
MINI_LAB_DIR = os.path.dirname(SRC_DIR)

DADOS_DIR = os.path.join(MINI_LAB_DIR, "dados")
RESULTADOS_DIR = os.path.join(MINI_LAB_DIR, "resultados")

ROTULOS = os.path.join(RESULTADOS_DIR, "rotulos.csv")
if not os.path.exists(ROTULOS):
    ROTULOS = os.path.join(SRC_DIR, "rotulos.csv")

GABARITO = os.path.join(DADOS_DIR, "gabarito_manual.csv")
if not os.path.exists(GABARITO):
    GABARITO = os.path.join(SRC_DIR, "gabarito_manual.csv")

MINIMO_PARA_PERCENTUAL = 10

st.set_page_config(
    page_title="Ouvidoria Estadual — Inteligência e Sentimentos",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling para visual ÚNICO, moderno e executivo
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    .hero-header {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0369a1 100%);
        padding: 2.2rem 2.5rem;
        border-radius: 18px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px -5px rgba(15, 23, 42, 0.25);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .hero-title {
        font-size: 2.1rem;
        font-weight: 800;
        margin-bottom: 0.4rem;
        letter-spacing: -0.02em;
    }
    
    .hero-subtitle {
        font-size: 1rem;
        opacity: 0.88;
        max-width: 850px;
        line-height: 1.5;
    }
    
    .kpi-card {
        background: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 14px;
        padding: 1.25rem 1.4rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .kpi-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 15px -3px rgba(0, 0, 0, 0.08);
    }
    .kpi-label {
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        font-weight: 700;
        color: #64748b;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 1.9rem;
        font-weight: 800;
        color: #0f172a;
    }
    .kpi-detail {
        font-size: 0.8rem;
        color: #475569;
        margin-top: 0.35rem;
    }
    
    .badge-limitrofe {
        background-color: #fef3c7;
        color: #b45309;
        padding: 0.25rem 0.6rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 700;
    }
    
    .badge-negativo {
        background-color: #fee2e2;
        color: #b91c1c;
        padding: 0.25rem 0.6rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 700;
    }
    
    .badge-positivo {
        background-color: #dcfce7;
        color: #15803d;
        padding: 0.25rem 0.6rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 700;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def carregar_dados(caminho):
    df = pd.read_csv(caminho)
    df["mes"] = df["data"].str.slice(0, 7)
    return df


def calcular_acuracia(df_rot):
    if not os.path.exists(GABARITO):
        return "Gabarito ausente"
    gab = pd.read_csv(GABARITO)
    junto = df_rot.merge(gab, on="id", suffixes=("_modelo", "_humano"))
    if junto.empty:
        return "Sem correspondência"
    acertos = (junto["sentimento_modelo"] == junto["sentimento_humano"]).sum()
    pct = 100 * acertos / len(junto)
    return f"{pct:.1f}% ({acertos}/{len(junto)} corretos)"


# ── Header Hero ──────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-header">
    <div class="hero-title">🏛️ Ouvidoria Geral do Estado — Painel de Sentimentos</div>
    <div class="hero-subtitle">
        Arquitetura Auditável: <b>O Modelo Classifica, o Código Conta</b>. 
        Garantia de integridade aritmética, rastreabilidade ponta a ponta e fila de revisão humana para casos limítrofes.
    </div>
</div>
""", unsafe_allow_html=True)

# ── Sidebar ──────────────────────────────────────────────────────────────
st.sidebar.header("⚙️ Configurações & Filtros")
arquivo_submetido = st.sidebar.file_uploader("Carregar outro arquivo de rótulos (CSV)", type=["csv"])
caminho_csv = arquivo_submetido if arquivo_submetido else ROTULOS

if not os.path.exists(caminho_csv) and not arquivo_submetido:
    st.warning("Arquivo `rotulos.csv` ainda não gerado. Execute a etapa de classificação primeiro.")
    st.stop()

df_completo = carregar_dados(caminho_csv)

# Filtros na sidebar
orgaos_disponiveis = ["Todos"] + sorted(df_completo["orgao"].dropna().unique().tolist())
orgao_filtro = st.sidebar.selectbox("Filtrar por Órgão:", orgaos_disponiveis)

sentimentos_disponiveis = ["Todos"] + sorted(df_completo["sentimento"].dropna().unique().tolist())
sentimento_filtro = st.sidebar.selectbox("Filtrar por Sentimento:", sentimentos_disponiveis)

ambiguidade_filtro = st.sidebar.radio("Ambiguidade / Rastreabilidade:", ["Todas", "Apenas Limítrofes (Fila)", "Apenas Claras"])

# Aplicação de filtros
df = df_completo.copy()
if orgao_filtro != "Todos":
    df = df[df["orgao"] == orgao_filtro]
if sentimento_filtro != "Todos":
    df = df[df["sentimento"] == sentimento_filtro]
if ambiguidade_filtro == "Apenas Limítrofes (Fila)":
    df = df[df["ambiguidade"] == "limitrofe"]
elif ambiguidade_filtro == "Apenas Claras":
    df = df[df["ambiguidade"] == "clara"]

n = len(df)
n_total = len(df_completo)

# ── 1. Ficha Técnica (Topo Obrigatório) ──────────────────────────────────
st.subheader("📋 1. Ficha Técnica do Levantamento")
k1, k2, k3, k4 = st.columns(4)

with k1:
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Manifestações Analisadas</div>
        <div class="kpi-value">{n} <span style="font-size:1rem;color:#64748b;">/ {n_total}</span></div>
        <div class="kpi-detail">Censo oficial do período</div>
    </div>
    """, unsafe_allow_html=True)

with k2:
    periodo_str = f"{df['data'].min()} a {df['data'].max()}" if not df.empty else "N/A"
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Período Coberto</div>
        <div class="kpi-value" style="font-size:1.45rem; line-height:2.2rem;">{periodo_str}</div>
        <div class="kpi-detail">Série contínua 2026</div>
    </div>
    """, unsafe_allow_html=True)

with k3:
    modelo_str = ", ".join(sorted(df_completo["modelo"].dropna().unique()))
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Modelo Classificador</div>
        <div class="kpi-value" style="font-size:1.45rem; line-height:2.2rem;">{modelo_str}</div>
        <div class="kpi-detail">Esquema estrito com Pydantic</div>
    </div>
    """, unsafe_allow_html=True)

with k4:
    acuracia = calcular_acuracia(df_completo)
    st.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-label">Acurácia contra Gabarito</div>
        <div class="kpi-value" style="font-size:1.45rem; line-height:2.2rem;">{acuracia}</div>
        <div class="kpi-detail">Conferência manual auditável</div>
    </div>
    """, unsafe_allow_html=True)

limitrofes = df[df["ambiguidade"] == "limitrofe"]
st.info(
    f"ℹ️ **Regra Institucional de Amostragem**: Estratos com menos de {MINIMO_PARA_PERCENTUAL} manifestações "
    "têm percentuais suprimidos para evitar distorções estatísticas. "
    f"Foram identificados **{len(limitrofes)} casos limítrofes ({100*len(limitrofes)/max(n,1):.1f}%)** que integram a Fila de Revisão Humana."
)

st.markdown("---")

# ── 2. Distribuição por Sentimento e KPIs ────────────────────────────────
st.subheader("📊 2. Distribuição Geral de Sentimentos")
sent_counts = df["sentimento"].value_counts()

cols = st.columns(4)
cores = {"negativo": "#ef4444", "positivo": "#10b981", "neutro": "#64748b", "misto": "#f59e0b"}
rotulos_pt = {"negativo": "Negativas", "positivo": "Positivas", "neutro": "Neutras", "misto": "Mistas"}

for i, sent in enumerate(["negativo", "positivo", "neutro", "misto"]):
    qnt = sent_counts.get(sent, 0)
    pct = (100 * qnt / n) if n > 0 else 0
    with cols[i]:
        st.metric(
            label=f"Polaridade {rotulos_pt[sent]}",
            value=f"{qnt} ({pct:.1f}%)",
            delta=f"{qnt} de {n} casos",
            delta_color="off"
        )

c_left, c_right = st.columns(2)
with c_left:
    st.markdown("##### 📌 Distribuição por Tema Predominante")
    st.bar_chart(df["tema"].value_counts(), horizontal=True)

with c_right:
    st.markdown("##### 🏷️ Distribuição por Tipo de Manifestação")
    st.bar_chart(df["tipo"].value_counts(), horizontal=True)

st.markdown("---")

# ── 3. Evolução Mensal e Regra do Denominador ────────────────────────────
st.subheader("📅 3. Série Temporal Mensal")
serie = df.groupby("mes").agg(
    total=("id", "count"),
    negativas=("sentimento", lambda s: (s == "negativo").sum()),
)
serie["percentual_negativas"] = (100 * serie["negativas"] / serie["total"]).round(1)
serie["base_suficiente"] = serie["total"] >= MINIMO_PARA_PERCENTUAL
serie["percentual_apresentado"] = serie.apply(
    lambda r: f"{r['percentual_negativas']}%" if r["base_suficiente"] else "Base insuficiente (<10)",
    axis=1
)

st.line_chart(serie["total"])
st.dataframe(
    serie.rename(columns={
        "total": "Total Registros",
        "negativas": "Negativas",
        "percentual_negativas": "% Calculado",
        "base_suficiente": "Sustenta Conclusão?",
        "percentual_apresentado": "Indicador Oficial Exibido"
    }),
    use_container_width=True
)

st.markdown("---")

# ── 4. Ranking por Órgão ────────────────────────────────────────────────
st.subheader("🏢 4. Diagnóstico por Órgão Estadual")
orgaos = df.groupby("orgao").agg(
    total=("id", "count"),
    negativas=("sentimento", lambda s: (s == "negativo").sum()),
)
orgaos["percentual_negativas"] = (100 * orgaos["negativas"] / orgaos["total"]).round(1)
orgaos = orgaos.sort_values("total", ascending=False)
orgaos["base_suficiente"] = orgaos["total"] >= MINIMO_PARA_PERCENTUAL
orgaos["indicador_oficial"] = orgaos.apply(
    lambda r: f"{r['percentual_negativas']}% ({int(r['negativas'])}/{int(r['total'])})"
    if r["base_suficiente"] else f"{int(r['negativas'])}/{int(r['total'])} (sem %: base <10)",
    axis=1
)

st.dataframe(
    orgaos.rename(columns={
        "total": "Manifestações",
        "negativas": "Negativas",
        "indicador_oficial": "Taxa de Rejeição Oficial",
        "base_suficiente": "Amostra Suficiente?"
    })[["Manifestações", "Negativas", "Taxa de Rejeição Oficial", "Amostra Suficiente?"]],
    use_container_width=True
)

st.markdown("---")

# ── 5. Fila de Revisão Humana ───────────────────────────────────────────
st.subheader("🔍 5. Fila de Trabalho para Revisão Humana (Casos Limítrofes)")
st.write(
    "Manifestações marcadas como **limítrofes** envolvem ironia, críticas cordiais ou elogios com ressalvas. "
    "Elas são priorizadas para conferência por servidor antes de qualquer publicação ou decisão administrativa."
)

if not limitrofes.empty:
    st.dataframe(
        limitrofes[["id", "data", "orgao", "sentimento", "tipo", "tema", "trecho_determinante"]],
        use_container_width=True,
        hide_index=True
    )
else:
    st.success("Nenhum caso limítrofe no filtro atual.")

with st.expander("📂 Ver todas as manifestações classificadas com metadados completos"):
    st.dataframe(df, use_container_width=True, hide_index=True)
