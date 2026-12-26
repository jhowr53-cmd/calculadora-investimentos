import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Dashboard de Investimentos",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Remove barra superior padrão do Streamlit e ajusta espaçamento no mobile
st.markdown(
    """
    <style>
        #MainMenu {visibility: hidden;}
        header[data-testid="stHeader"] {display: none;}
        [data-testid="stToolbar"] {display: none;}
        .block-container {padding-top: 1.2rem; padding-bottom: 2.5rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt_brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


st.title("Dashboard de Investimentos")

# Controles diretos na tela (fáceis de editar no celular e no computador)
with st.expander("Editar valores da simulação", expanded=True):
    c1, c2 = st.columns(2)
    with c1:
        saldo_inicial = st.number_input(
            "Saldo inicial (R$)",
            min_value=0.0,
            value=1000.0,
            step=100.0,
            format="%.2f",
            key="saldo_inicial",
        )
        taxa_anual = st.number_input(
            "Taxa anual (%)",
            min_value=0.0,
            value=10.0,
            step=0.5,
            format="%.2f",
            key="taxa_anual",
        )
    with c2:
        aporte_mensal = st.number_input(
            "Aporte mensal (R$)",
            min_value=0.0,
            value=500.0,
            step=50.0,
            format="%.2f",
            key="aporte_mensal",
        )
        anos = st.number_input(
            "Prazo (anos)",
            min_value=1,
            max_value=50,
            value=10,
            step=1,
            key="anos",
        )

    f1, f2, f3 = st.columns([1.2, 1.5, 1.2])
    with f1:
        tipo_grafico = st.radio(
            "Tipo de gráfico",
            options=["Gráfico de linhas", "Gráfico de pizza"],
            index=0,
        )
    with f2:
        series_selecionadas = st.multiselect(
            "O que exibir",
            options=["Patrimônio total", "Total aportado", "Juros acumulados"],
            default=["Patrimônio total", "Total aportado", "Juros acumulados"],
        )
    with f3:
        granularidade = st.radio(
            "Granularidade",
            options=["Anual", "Mensal"],
            index=0,
        )

# Cálculo de juros compostos mensais
taxa_mensal = (1.0 + taxa_anual / 100.0) ** (1.0 / 12.0) - 1.0
meses = int(anos * 12)

saldo = float(saldo_inicial)
total_aportado = float(saldo_inicial)
registros = []

for mes in range(1, meses + 1):
    saldo = saldo * (1.0 + taxa_mensal) + aporte_mensal
    total_aportado += aporte_mensal
    juros_acum = saldo - total_aportado
    registros.append(
        {
            "Mês": mes,
            "Ano": (mes - 1) // 12 + 1,
            "Patrimônio total": saldo,
            "Total aportado": total_aportado,
            "Juros acumulados": juros_acum,
        }
    )

df_mensal = pd.DataFrame(registros)
df_anual = df_mensal.groupby("Ano", as_index=False).last()[
    ["Ano", "Patrimônio total", "Total aportado", "Juros acumulados"]
]

patrimonio_final = float(df_mensal["Patrimônio total"].iloc[-1])
aportado_final = float(df_mensal["Total aportado"].iloc[-1])
juros_final = float(df_mensal["Juros acumulados"].iloc[-1])

# Cards de resumo
m1, m2, m3 = st.columns(3)
m1.metric("Patrimônio total", fmt_brl(patrimonio_final))
m2.metric("Total aportado", fmt_brl(aportado_final))
m3.metric("Juros acumulados", fmt_brl(juros_final))

config_plotly = {
    "displayModeBar": False,
    "scrollZoom": False,
    "doubleClick": False,
    "responsive": True,
}

if not series_selecionadas:
    st.warning("Selecione pelo menos uma opção em 'O que exibir'.")
else:
    if tipo_grafico == "Gráfico de linhas":
        base_df = df_mensal if granularidade == "Mensal" else df_anual
        eixo_x = "Mês" if granularidade == "Mensal" else "Ano"

        fig = go.Figure()
        cores = {
            "Patrimônio total": "#1f77b4",
            "Total aportado": "#2ca02c",
            "Juros acumulados": "#ff7f0e",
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
            xaxis=dict(title=eixo_x, fixedrange=True),
            yaxis=dict(tickformat=",.2f", separatethousands=True, fixedrange=True),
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

        fig_pie = px.pie(df_pizza, names="Categoria", values="Valor", hole=0.35)
        fig_pie.update_traces(
            customdata=df_pizza["Valor_fmt"],
            textinfo="label+percent",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Valor exato: %{customdata}<br>"
                "Participação: %{percent}<extra></extra>"
            ),
        )
        fig_pie.update_layout(margin=dict(l=10, r=10, t=20, b=10))
        st.plotly_chart(fig_pie, use_container_width=True, config=config_plotly)

st.subheader("Tabela detalhada (valores exatos)")
tabela_exibicao = df_anual.copy()
for col in ["Patrimônio total", "Total aportado", "Juros acumulados"]:
    tabela_exibicao[col] = tabela_exibicao[col].apply(fmt_brl)

st.dataframe(tabela_exibicao, use_container_width=True, hide_index=True)
