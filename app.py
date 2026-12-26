import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Calculadora de Investimentos",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Visual moderno azul e verde, cantos arredondados e barra superior limpa
st.markdown(
    """
    <style>
        :root {
            --accent-blue: #0ea5e9;
            --accent-green: #10b981;
        }
        #MainMenu {visibility: hidden;}
        header[data-testid="stHeader"] {display: none;}
        [data-testid="stToolbar"] {display: none;}
        .block-container {
            padding-top: 1.25rem;
            padding-bottom: 3rem;
            max-width: 1120px;
        }

        /* Expander e cards menos quadrados */
        [data-testid="stExpander"] {
            border-radius: 18px !important;
            border: 1px solid rgba(14, 165, 233, 0.28) !important;
            background: linear-gradient(145deg, rgba(14, 165, 233, 0.08), rgba(16, 185, 129, 0.06)) !important;
            overflow: hidden;
        }
        [data-testid="stExpander"] summary {
            border-radius: 18px !important;
            font-weight: 600;
        }

        /* Inputs arredondados */
        div[data-baseweb="input"] > div,
        div[data-baseweb="select"] > div {
            border-radius: 12px !important;
            border-color: rgba(14, 165, 233, 0.35) !important;
        }

        /* Tags do multiselect em azul/verde */
        span[data-baseweb="tag"] {
            background: linear-gradient(135deg, #0284c7, #059669) !important;
            color: #ffffff !important;
            border-radius: 999px !important;
            font-weight: 500;
        }

        /* Radio em verde-água */
        div[role="radiogroup"] label > div:first-child {
            border-color: #10b981 !important;
        }

        /* Botão principal de simular */
        div.stButton > button[kind="primary"] {
            width: 100%;
            border: none;
            border-radius: 14px;
            padding: 0.72rem 1.2rem;
            font-weight: 700;
            font-size: 1rem;
            color: #ffffff;
            background: linear-gradient(135deg, #0284c7 0%, #10b981 100%);
            box-shadow: 0 8px 22px rgba(16, 185, 129, 0.25);
            transition: transform 0.15s ease, filter 0.15s ease;
        }
        div.stButton > button[kind="primary"]:hover {
            filter: brightness(1.06);
            transform: translateY(-1px);
        }

        /* Cards de métricas */
        .kpi-card {
            border-radius: 18px;
            padding: 1rem 1.15rem;
            background: linear-gradient(160deg, rgba(15, 23, 42, 0.85), rgba(15, 118, 110, 0.22));
            border: 1px solid rgba(56, 189, 248, 0.28);
            margin-bottom: 0.65rem;
        }
        .kpi-label {
            font-size: 0.85rem;
            color: #94a3b8;
            margin-bottom: 0.25rem;
        }
        .kpi-value {
            font-size: 1.55rem;
            font-weight: 700;
            color: #ecfeff;
            letter-spacing: -0.02em;
        }
        .hero-banner {
            border-radius: 20px;
            padding: 1.15rem 1.35rem;
            margin-bottom: 1rem;
            background: linear-gradient(125deg, rgba(2, 132, 199, 0.22), rgba(16, 185, 129, 0.2));
            border: 1px solid rgba(52, 211, 153, 0.3);
        }
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt_brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


if "sim_params" not in st.session_state:
    st.session_state.sim_params = {
        "saldo_inicial": 1000.0,
        "aporte_mensal": 500.0,
        "taxa_anual": 10.0,
        "anos": 10,
        "tipo_grafico": "Gráfico de linhas",
        "series": ["Patrimônio total", "Total aportado", "Juros acumulados"],
        "granularidade": "Anual",
    }

st.markdown(
    """
    <div class="hero-banner">
        <h2 style="margin:0; font-weight:700;">Calculadora de Investimentos</h2>
        <p style="margin:0.25rem 0 0; color:#cbd5e1; font-size:0.95rem;">
            Simulação interativa com juros compostos, valores exatos em reais e visualização em azul e verde.
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("Editar valores da simulação", expanded=True):
    c1, c2 = st.columns(2)
    with c1:
        saldo_input = st.number_input(
            "Saldo inicial (R$)",
            min_value=0.0,
            value=float(st.session_state.sim_params["saldo_inicial"]),
            step=100.0,
            format="%.2f",
        )
        taxa_input = st.number_input(
            "Taxa anual (%)",
            min_value=0.0,
            value=float(st.session_state.sim_params["taxa_anual"]),
            step=0.5,
            format="%.2f",
        )
    with c2:
        aporte_input = st.number_input(
            "Aporte mensal (R$)",
            min_value=0.0,
            value=float(st.session_state.sim_params["aporte_mensal"]),
            step=50.0,
            format="%.2f",
        )
        anos_input = st.number_input(
            "Prazo (anos)",
            min_value=1,
            max_value=50,
            value=int(st.session_state.sim_params["anos"]),
            step=1,
        )

    f1, f2, f3 = st.columns([1.15, 1.6, 1.05])
    with f1:
        tipo_input = st.radio(
            "Tipo de gráfico",
            options=["Gráfico de linhas", "Gráfico de pizza"],
            index=0 if st.session_state.sim_params["tipo_grafico"] == "Gráfico de linhas" else 1,
        )
    with f2:
        series_input = st.multiselect(
            "O que exibir",
            options=["Patrimônio total", "Total aportado", "Juros acumulados"],
            default=st.session_state.sim_params["series"],
        )
    with f3:
        gran_input = st.radio(
            "Granularidade",
            options=["Anual", "Mensal"],
            index=0 if st.session_state.sim_params["granularidade"] == "Anual" else 1,
        )

    if st.button("Calcular simulação", type="primary"):
        st.session_state.sim_params = {
            "saldo_inicial": float(saldo_input),
            "aporte_mensal": float(aporte_input),
            "taxa_anual": float(taxa_input),
            "anos": int(anos_input),
            "tipo_grafico": tipo_input,
            "series": series_input,
            "granularidade": gran_input,
        }
        st.rerun()

params = st.session_state.sim_params
taxa_mensal = (1.0 + params["taxa_anual"] / 100.0) ** (1.0 / 12.0) - 1.0
meses = int(params["anos"] * 12)

saldo = float(params["saldo_inicial"])
total_aportado = float(params["saldo_inicial"])
registros = []

for mes in range(1, meses + 1):
    saldo_anterior = saldo
    juros_mes = saldo_anterior * taxa_mensal
    saldo = saldo_anterior + juros_mes + float(params["aporte_mensal"])
    total_aportado += float(params["aporte_mensal"])
    juros_acum = saldo - total_aportado

    registros.append(
        {
            "Mês": mes,
            "Ano": (mes - 1) // 12 + 1,
            "Juros do mês": juros_mes,
            "Patrimônio total": saldo,
            "Total aportado": total_aportado,
            "Juros acumulados": juros_acum,
        }
    )

df_mensal = pd.DataFrame(registros)

df_anual = (
    df_mensal.groupby("Ano", as_index=False)
    .agg(
        {
            "Juros do mês": "sum",
            "Patrimônio total": "last",
            "Total aportado": "last",
            "Juros acumulados": "last",
        }
    )
    .rename(columns={"Juros do mês": "Juros no ano"})
)

patrimonio_final = float(df_mensal["Patrimônio total"].iloc[-1])
aportado_final = float(df_mensal["Total aportado"].iloc[-1])
juros_final = float(df_mensal["Juros acumulados"].iloc[-1])

k1, k2, k3 = st.columns(3)
with k1:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Patrimônio total</div><div class="kpi-value">{fmt_brl(patrimonio_final)}</div></div>',
        unsafe_allow_html=True,
    )
with k2:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Total aportado</div><div class="kpi-value">{fmt_brl(aportado_final)}</div></div>',
        unsafe_allow_html=True,
    )
with k3:
    st.markdown(
        f'<div class="kpi-card"><div class="kpi-label">Juros acumulados</div><div class="kpi-value">{fmt_brl(juros_final)}</div></div>',
        unsafe_allow_html=True,
    )

config_plotly = {
    "displayModeBar": False,
    "scrollZoom": False,
    "doubleClick": False,
    "responsive": True,
}

series_selecionadas = params["series"]
if not series_selecionadas:
    st.warning("Selecione pelo menos uma opção em 'O que exibir' e clique em Calcular simulação.")
else:
    if params["tipo_grafico"] == "Gráfico de linhas":
        base_df = df_mensal if params["granularidade"] == "Mensal" else df_anual
        eixo_x = "Mês" if params["granularidade"] == "Mensal" else "Ano"

        fig = go.Figure()
        cores = {
            "Patrimônio total": "#0284c7",
            "Total aportado": "#10b981",
            "Juros acumulados": "#38bdf8",
        }

        for serie in series_selecionadas:
            y_vals = base_df[serie].tolist()
            textos = [fmt_brl(v) for v in y_vals]
            fig.add_trace(
                go.Scatter(
                    x=base_df[eixo_x],
                    y=y_vals,
                    name=serie,
                    mode="lines+markers",
                    line=dict(width=3, color=cores.get(serie)),
                    marker=dict(size=6),
                    customdata=textos,
                    hovertemplate=(
                        f"<b>{serie}</b><br>"
                        f"{eixo_x}: %{{x}}<br>"
                        "Valor exato: %{customdata}<extra></extra>"
                    ),
                )
            )

        fig.update_layout(
            hovermode="x unified",
            dragmode=False,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(15, 23, 42, 0.35)",
            xaxis=dict(title=eixo_x, fixedrange=True, showgrid=False),
            yaxis=dict(
                tickformat=",.2f",
                separatethousands=True,
                fixedrange=True,
                gridcolor="rgba(148, 163, 184, 0.16)",
            ),
            legend=dict(
                orientation="h",
                yanchor="bottom",
                y=1.08,
                xanchor="left",
                x=0,
            ),
            margin=dict(l=10, r=10, t=55, b=10),
        )
        st.plotly_chart(fig, use_container_width=True, config=config_plotly)

    else:
        mapa_valores = {
            "Patrimônio total": patrimonio_final,
            "Total aportado": aportado_final,
            "Juros acumulados": juros_final,
        }
        if "Patrimônio total" in series_selecionadas and (
            "Total aportado" in series_selecionadas
            or "Juros acumulados" in series_selecionadas
        ):
            st.info(
                "No gráfico de pizza, a composição usa **Total aportado** e **Juros acumulados** para não duplicar o Patrimônio total."
            )
            fatias = [
                ("Total aportado", aportado_final),
                ("Juros acumulados", juros_final),
            ]
        else:
            fatias = [(s, mapa_valores[s]) for s in series_selecionadas]

        df_pizza = pd.DataFrame(fatias, columns=["Categoria", "Valor"])
        df_pizza["Valor_fmt"] = df_pizza["Valor"].apply(fmt_brl)

        fig_pie = px.pie(
            df_pizza,
            names="Categoria",
            values="Valor",
            hole=0.42,
            color="Categoria",
            color_discrete_map={
                "Total aportado": "#10b981",
                "Juros acumulados": "#0284c7",
                "Patrimônio total": "#0ea5e9",
            },
        )
        fig_pie.update_traces(
            customdata=df_pizza["Valor_fmt"],
            textinfo="label+percent",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Valor exato: %{customdata}<br>"
                "Participação: %{percent}<extra></extra>"
            ),
        )
        fig_pie.update_layout(
            paper_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=20, b=10),
        )
        st.plotly_chart(fig_pie, use_container_width=True, config=config_plotly)

st.subheader("Tabela detalhada (valores exatos)")

if params["granularidade"] == "Mensal":
    tabela_exibicao = df_mensal.copy()
    cols_moeda = ["Juros do mês", "Total aportado", "Juros acumulados", "Patrimônio total"]
    colunas_finais = ["Mês", "Ano"] + cols_moeda
else:
    tabela_exibicao = df_anual.copy()
    cols_moeda = ["Juros no ano", "Total aportado", "Juros acumulados", "Patrimônio total"]
    colunas_finais = ["Ano"] + cols_moeda

for col in cols_moeda:
    tabela_exibicao[col] = tabela_exibicao[col].apply(fmt_brl)

colunas_finais = list(dict.fromkeys(colunas_finais))
tabela_exibicao = tabela_exibicao.loc[:, colunas_finais]
tabela_exibicao.columns = [f"{c} " if idx != colunas_finais.index(c) else c for idx, c in enumerate(tabela_exibicao.columns)]

st.dataframe(tabela_exibicao, use_container_width=True, hide_index=True)
