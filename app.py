"""Simulador de Carteira de Investimentos Brasileiros."""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from calculadora import (
    simular_cdb,
    simular_lci_lca,
    simular_tesouro_selic,
    simular_tesouro_ipca,
    simular_tesouro_prefixado,
    simular_fundo,
    ResultadoInvestimento,
)

# ─── Configuração da página ──────────────────────────────────────────────────

st.set_page_config(
    page_title="Simulador de Investimentos BR",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS customizado ─────────────────────────────────────────────────────────

st.markdown(
    """
    <style>
    /* ── Remove header/toolbar do Streamlit ── */
    header[data-testid="stHeader"] { display: none !important; }
    #MainMenu { display: none !important; }
    .stDeployButton { display: none !important; }
    div[data-testid="stToolbar"] { display: none !important; }

    /* ── Fundo e texto base ── */
    .stApp { background-color: #0E1117; }
    .stApp, .stApp p, .stApp span, .stApp div,
    .stApp label, .stApp li, .stApp td, .stApp th {
        color: #E8EDF2;
    }

    /* ── Sidebar ── */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0D1B2A 0%, #102035 100%);
        border-right: 1px solid #1E3A5F;
    }
    /* Todos os textos da sidebar: labels de inputs, sliders, captions */
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] div,
    section[data-testid="stSidebar"] .stMarkdown {
        color: #D6E4F0 !important;
    }
    /* Valores dentro dos inputs numéricos da sidebar */
    section[data-testid="stSidebar"] input {
        color: #FFFFFF !important;
        background-color: #1A2E45 !important;
        border-color: #2A4A6B !important;
    }
    /* Valor atual do slider */
    section[data-testid="stSidebar"] [data-testid="stTickBarMin"],
    section[data-testid="stSidebar"] [data-testid="stTickBarMax"] {
        color: #A8C4DE !important;
    }

    /* ── Slider: trilho e thumb ── */
    [data-testid="stSlider"] [role="slider"] {
        background-color: #4FC3F7 !important;
        border-color: #4FC3F7 !important;
    }
    [data-testid="stSlider"] > div > div > div > div {
        background: #4FC3F7 !important;
    }

    /* ── Cards de métricas ── */
    div[data-testid="metric-container"] {
        background: #112240;
        border: 1px solid #1E3A5F;
        border-radius: 12px;
        padding: 16px 20px;
        transition: transform 0.2s;
    }
    div[data-testid="metric-container"]:hover {
        transform: translateY(-2px);
        border-color: #4FC3F7;
    }
    div[data-testid="metric-container"] label {
        color: #7EC8E3 !important;
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        letter-spacing: 0.05em;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        color: #FFFFFF !important;
        font-size: 1.4rem !important;
        font-weight: 700 !important;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricDelta"] svg { display: none; }
    div[data-testid="metric-container"] div[data-testid="stMetricDelta"] {
        color: #63D68D !important;
        font-weight: 600 !important;
    }

    /* ── Card destaque ── */
    .best-card {
        background: linear-gradient(135deg, #0D3B2E 0%, #1B5E3B 100%);
        border: 2px solid #4CAF50;
        border-radius: 16px;
        padding: 24px;
        margin: 16px 0;
        box-shadow: 0 4px 24px rgba(76,175,80,0.2);
    }
    .best-card h2 { color: #B9F0C8; margin: 0 0 4px 0; font-size: 1.1rem; }
    .best-card h1 { color: #6EE89A; margin: 0; font-size: 2rem; font-weight: 800; }
    .best-card p  { color: #D4F5E0; margin: 8px 0 0 0; font-size: 0.9rem; }

    /* ── Tabela ── */
    .stDataFrame { border-radius: 12px; overflow: hidden; }
    thead tr th {
        background: #112240 !important;
        color: #7EC8E3 !important;
        font-weight: 700 !important;
        border-bottom: 2px solid #1E3A5F !important;
    }
    tbody tr td { color: #E8EDF2 !important; }
    tbody tr:hover td { background: #1A2E4A !important; }

    /* ── Separadores ── */
    hr { border-color: #1E3A5F; }

    /* ── Títulos de seção da sidebar ── */
    .sidebar-title {
        color: #7EC8E3;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin: 20px 0 8px 0;
    }

    /* ── Títulos e texto do corpo principal ── */
    h1, h2, h3 { color: #FFFFFF !important; }
    .stMarkdown p { color: #D0DCE8; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ─── Sidebar — parâmetros ────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 📊 Simulador")
    st.markdown("Investimentos Brasileiros")
    st.divider()

    st.markdown('<p class="sidebar-title">💰 Aportes</p>', unsafe_allow_html=True)
    valor_inicial = st.number_input(
        "Valor inicial (R$)", min_value=100.0, max_value=10_000_000.0,
        value=10_000.0, step=500.0, format="%.2f",
    )
    aporte_mensal = st.number_input(
        "Aporte mensal (R$)", min_value=0.0, max_value=100_000.0,
        value=500.0, step=100.0, format="%.2f",
    )
    prazo_meses = st.slider("Prazo (meses)", min_value=1, max_value=120, value=36, step=1)

    st.markdown('<p class="sidebar-title">📈 Taxas de referência</p>', unsafe_allow_html=True)
    cdi_anual = st.number_input("CDI / Selic (% a.a.)", min_value=1.0, max_value=30.0, value=10.5, step=0.1) / 100
    ipca_anual = st.number_input("IPCA (% a.a.)", min_value=0.1, max_value=20.0, value=4.8, step=0.1) / 100

    st.markdown('<p class="sidebar-title">🏦 CDB</p>', unsafe_allow_html=True)
    cdb_pct_cdi = st.slider("% do CDI", 80, 130, 100, key="cdb") / 100

    st.markdown('<p class="sidebar-title">🏡 LCI / LCA</p>', unsafe_allow_html=True)
    lci_pct_cdi = st.slider("LCI — % do CDI", 70, 100, 90, key="lci") / 100
    lca_pct_cdi = st.slider("LCA — % do CDI", 70, 100, 88, key="lca") / 100

    st.markdown('<p class="sidebar-title">🏛 Tesouro IPCA+</p>', unsafe_allow_html=True)
    ipca_spread = st.number_input("Spread (% a.a.)", min_value=0.1, max_value=10.0, value=6.0, step=0.1) / 100

    st.markdown('<p class="sidebar-title">🏛 Tesouro Prefixado</p>', unsafe_allow_html=True)
    taxa_pre = st.number_input("Taxa fixa (% a.a.)", min_value=1.0, max_value=20.0, value=12.5, step=0.1) / 100

    st.markdown('<p class="sidebar-title">📁 Fundo de Investimento</p>', unsafe_allow_html=True)
    fundo_rent = st.number_input("Rentabilidade bruta (% a.a.)", min_value=1.0, max_value=30.0, value=12.0, step=0.1) / 100
    fundo_adm = st.number_input("Taxa de administração (% a.a.)", min_value=0.0, max_value=5.0, value=1.0, step=0.1) / 100

    st.divider()
    st.caption("Valores aproximados para fins didáticos. Não constitui recomendação de investimento.")

# ─── Simulações ──────────────────────────────────────────────────────────────

kwargs = dict(
    valor_inicial=valor_inicial,
    aporte_mensal=aporte_mensal,
    prazo_meses=prazo_meses,
    cdi_anual=cdi_anual,
    ipca_anual=ipca_anual,
)

resultados: list[ResultadoInvestimento] = [
    simular_cdb(**kwargs, percentual_cdi=cdb_pct_cdi),
    simular_lci_lca(**kwargs, percentual_cdi=lci_pct_cdi, sigla="LCI"),
    simular_lci_lca(**kwargs, percentual_cdi=lca_pct_cdi, sigla="LCA"),
    simular_tesouro_selic(**kwargs),
    simular_tesouro_ipca(**kwargs, spread_anual=ipca_spread),
    simular_tesouro_prefixado(**kwargs, taxa_fixa_anual=taxa_pre),
    simular_fundo(**kwargs, rentabilidade_bruta_anual=fundo_rent, taxa_adm_anual=fundo_adm),
]

total_investido = valor_inicial + aporte_mensal * prazo_meses
melhor = max(resultados, key=lambda r: r.valor_final_liquido)

# ─── Cabeçalho ───────────────────────────────────────────────────────────────

st.markdown("# 📈 Simulador de Investimentos Brasileiros")
st.markdown(
    f"Comparando **{len(resultados)} produtos** · "
    f"Prazo: **{prazo_meses} meses** · "
    f"Total aportado: **R$ {total_investido:,.2f}**"
)
st.divider()

# ─── Destaque: melhor investimento ───────────────────────────────────────────

col_best, col_pad = st.columns([2, 3])
with col_best:
    ganho_liq = melhor.valor_final_liquido - total_investido
    st.markdown(
        f"""
        <div class="best-card">
            <h2>🏆 Melhor retorno líquido</h2>
            <h1>{melhor.nome}</h1>
            <p>Valor final: <strong>R$ {melhor.valor_final_liquido:,.2f}</strong>
               &nbsp;|&nbsp; Ganho: <strong>+R$ {ganho_liq:,.2f}</strong>
               &nbsp;|&nbsp; {'✅ Isento de IR' if melhor.isento_ir else f'IR: {15 if prazo_meses > 24 else (17.5 if prazo_meses > 12 else (20 if prazo_meses > 6 else 22.5)):.1f}%'}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ─── Métricas rápidas ────────────────────────────────────────────────────────

st.markdown("### Resumo dos melhores resultados")
cols = st.columns(4)
top4 = sorted(resultados, key=lambda r: r.valor_final_liquido, reverse=True)[:4]
for col, res in zip(cols, top4):
    delta_str = f"+{res.rentabilidade_liquida_pct:.1f}% líq."
    col.metric(
        label=res.nome,
        value=f"R$ {res.valor_final_liquido:,.0f}",
        delta=delta_str,
    )

st.divider()

# ─── Gráficos ────────────────────────────────────────────────────────────────

tab_liquido, tab_bruto = st.tabs(["📉 Patrimônio Líquido (após IR)", "📈 Patrimônio Bruto"])

meses_eixo = list(range(1, prazo_meses + 1))

def build_fig(usar_liquido: bool) -> go.Figure:
    fig = go.Figure()

    # Linha de custo (total aportado)
    aportado_mes = [valor_inicial + aporte_mensal * m for m in meses_eixo]
    fig.add_trace(go.Scatter(
        x=meses_eixo, y=aportado_mes,
        name="Total Aportado",
        line=dict(color="#546E7A", width=1.5, dash="dot"),
        hovertemplate="Mês %{x}<br>Aportado: R$ %{y:,.2f}<extra></extra>",
    ))

    for res in resultados:
        serie = res.evolucao_liquida if usar_liquido else res.evolucao_bruta
        largura = 3 if res.nome == melhor.nome else 1.5
        fig.add_trace(go.Scatter(
            x=meses_eixo, y=serie,
            name=res.nome,
            line=dict(color=res.cor, width=largura),
            hovertemplate=f"<b>{res.nome}</b><br>Mês %{{x}}<br>R$ %{{y:,.2f}}<extra></extra>",
        ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0E1117",
        plot_bgcolor="#0E1117",
        font=dict(family="Inter, sans-serif", color="#CFD8DC"),
        legend=dict(
            orientation="h",
            yanchor="bottom", y=1.02,
            xanchor="left", x=0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11),
        ),
        xaxis=dict(
            title="Meses",
            gridcolor="#1E3A5F",
            linecolor="#1E3A5F",
            tickfont=dict(size=11),
        ),
        yaxis=dict(
            title="Patrimônio (R$)",
            gridcolor="#1E3A5F",
            linecolor="#1E3A5F",
            tickformat=",.0f",
            tickprefix="R$ ",
            tickfont=dict(size=11),
        ),
        hovermode="x unified",
        margin=dict(l=10, r=10, t=40, b=10),
        height=460,
    )
    return fig

with tab_liquido:
    st.plotly_chart(build_fig(usar_liquido=True), use_container_width=True)

with tab_bruto:
    st.plotly_chart(build_fig(usar_liquido=False), use_container_width=True)

# ─── Tabela comparativa ───────────────────────────────────────────────────────

st.markdown("### Comparativo detalhado")

dados = []
for res in sorted(resultados, key=lambda r: r.valor_final_liquido, reverse=True):
    ir_label = "Isento" if res.isento_ir else f"{15 if prazo_meses > 24 else (17.5 if prazo_meses > 12 else (20 if prazo_meses > 6 else 22.5)):.1f}%"
    melhor_flag = "🏆" if res.nome == melhor.nome else ""
    dados.append({
        "": melhor_flag,
        "Investimento": res.nome,
        "Valor Final Bruto": f"R$ {res.valor_final_bruto:,.2f}",
        "Valor Final Líquido": f"R$ {res.valor_final_liquido:,.2f}",
        "Rent. Bruta": f"{res.rentabilidade_bruta_pct:.2f}%",
        "Rent. Líquida": f"{res.rentabilidade_liquida_pct:.2f}%",
        "Rent. Real": f"{res.rentabilidade_real_pct:.2f}%",
        "IR": ir_label,
    })

df = pd.DataFrame(dados)
st.dataframe(
    df,
    use_container_width=True,
    hide_index=True,
    column_config={
        "": st.column_config.TextColumn(width="small"),
        "Investimento": st.column_config.TextColumn(width="medium"),
        "Valor Final Bruto": st.column_config.TextColumn(width="medium"),
        "Valor Final Líquido": st.column_config.TextColumn(width="medium"),
        "Rent. Bruta": st.column_config.TextColumn(width="small"),
        "Rent. Líquida": st.column_config.TextColumn(width="small"),
        "Rent. Real": st.column_config.TextColumn(width="small"),
        "IR": st.column_config.TextColumn(width="small"),
    },
)

# ─── Rodapé ──────────────────────────────────────────────────────────────────

st.divider()
cols_footer = st.columns(3)
cols_footer[0].markdown("**Alíquota de IR aplicada**")
cols_footer[0].markdown(
    "| Prazo | Alíquota |\n|---|---|\n"
    "| Até 6 meses | 22,5% |\n"
    "| 7 – 12 meses | 20,0% |\n"
    "| 13 – 24 meses | 17,5% |\n"
    "| Acima de 24 meses | 15,0% |"
)
cols_footer[1].markdown("**Notas metodológicas**")
cols_footer[1].markdown(
    "- Rentabilidade real calculada descontando IPCA acumulado\n"
    "- LCI/LCA isentos de IR para pessoa física\n"
    "- Fundo: IR sobre ganho no resgate (simplificado)\n"
    "- Tesouro Selic ≈ 100% da Selic/CDI"
)
cols_footer[2].markdown("**Sobre**")
cols_footer[2].markdown(
    "Simulador didático para comparação de investimentos de renda fixa brasileiros. "
    "Não constitui recomendação de investimento. Consulte um assessor certificado."
)
