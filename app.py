import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Dashboard de Investimentos",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Remove a barra superior padrão do Streamlit e o menu de deploy no topo
st.markdown(
    """
    <style>
        #MainMenu {visibility: hidden;}
        header[data-testid="stHeader"] {display: none;}
        [data-testid="stToolbar"] {display: none;}
        .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


def fmt_brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


with st.sidebar:
    st.header("Parâmetros do Dashboard")
    saldo_inicial = st.number_input(
        "Saldo inicial (R$)", min_value=0.0, value=1000.0, step=100.0, format="%.2f"
    )
    aporte_mensal = st.number_input(
        "Aporte mensal (R$)", min_value=0.0, value=500.0, step=50.0, format="%.2f"
    )
    taxa_anual = st.number_input(
        "Taxa anual (%)", min_value=0.0, value=10.0, step=0.5, format="%.2f"
    )
    anos = st.number_input("Prazo (anos)", min_value=1, max_value=50, value=10, step=1)

    st.divider()
    tipo_grafico = st.radio(
        "Tipo de gráfico",
        options=["Gráfico de linhas", "Gráfico de pizza"],
        index=0,
    )
    series_selecionadas = st.multiselect(
        "O que exibir no dashboard",
        options=["Patrimônio total", "Total aportado", "Juros acumulados"],
        default=["Patrimônio total", "Total aportado", "Juros acumulados"],
    )
    granulares = st.radio(
        "Granularidade da linha",
        options=["Mensal", "Anual"],
        index=1,
    )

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
            "Período": f"Ano {(mes - 1) // 12 + 1} (Mês {mes})",
            "Patrimônio total": saldo,
            "Total aportado": total_aportado,
            "Juros acumulados": juros_acum,
        }
    )

df_mensal = pd.DataFrame(registros)
df_anual = (
    df_mensal.groupby("Ano", as_index=False)
    .last()[["Ano", "Patrimônio total", "Total aportado", "Juros acumulados"]]
)

patrimonio_final = float(df_mensal["Patrimônio total"].iloc[-1])
aportado_final = float(df_mensal["Total aportado"].iloc[-1])
juros_final = float(df_mensal["Juros acumulados"].iloc[-1])

st.title("Dashboard de Evolução de Investimentos")

k1, k2, k3 = st.columns(3)
k1.metric("Patrimônio total", fmt_brl(patrimonio_final))
k2.metric("Total aportado", fmt_brl(aportado_final))
k3.metric("Juros acumulados", fmt_brl(juros_final))

if not series_selecionadas:
    st.warning("Selecione pelo menos uma série no painel lateral para exibir o gráfico.")
else:
    if tipo_grafico == "Gráfico de linhas":
        base_df = df_mensal if granulares == "Mensal" else df_anual
        eixo_x = "Mês" if granulares == "Mensal" else "Ano"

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
            yaxis=dict(tickformat=",.2f", separatethousands=True),
            xaxis=dict(title=eixo_x),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
            margin=dict(l=10, r=10, t=40, b=10),
        )
        st.plotly_chart(fig, use_container_width=True)

    else:
        mapa_valores = {
            "Patrimônio total": patrimonio_final,
            "Total aportado": aportado_final,
            "Juros acumulados": juros_final,
        }
        if "Patrimônio total" in series_selecionadas and (
            "Total aportado" in series_selecionadas or "Juros acumulados" in series_selecionadas
        ):
            st.info(
                "No gráfico de pizza, a composição exata do patrimônio final usa **Total aportado** e **Juros acumulados** "
                "(para não duplicar o Patrimônio total)."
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
            hole=0.35,
        )
        fig_pie.update_traces(
            customdata=df_pizza["Valor_fmt"],
            textinfo="label+percent",
            hovertemplate="<b>%{label}</b><br>Valor exato: %{customdata}<br>Participação: %{percent}<extra></extra>",
        )
        st.plotly_chart(fig_pie, use_container_width=True)

st.subheader("Tabela detalhada (valores exatos)")
tabela_exibicao = df_anual.copy()
for col in ["Patrimônio total", "Total aportado", "Juros acumulados"]:
    tabela_exibicao[col] = tabela_exibicao[col].apply(fmt_brl)

st.dataframe(tabela_exibicao, use_container_width=True, hide_index=True)
