import pandas as pd
import streamlit as st

st.set_page_config(page_title="Calculadora de Juros Compostos", layout="centered")

st.title("Calculadora de Juros Compostos")
st.write("Simule o crescimento do seu investimento com aportes mensais.")

col1, col2 = st.columns(2)
with col1:
    saldo_inicial = st.number_input("Saldo inicial (R$)", min_value=0.0, value=125000.0, step=1000.0)
    taxa_anual = st.number_input("Taxa anual (%)", min_value=0.0, value=10.0, step=0.5)
with col2:
    aporte_mensal = st.number_input("Aporte mensal (R$)", min_value=0.0, value=1000.0, step=100.0)
    anos = st.number_input("Prazo (anos)", min_value=1, max_value=50, value=7, step=1)

taxa_mensal = (1 + taxa_anual / 100) ** (1 / 12) - 1
meses = int(anos * 12)

saldo = float(saldo_inicial)
total_investido = float(saldo_inicial)
historico = []

for mes in range(1, meses + 1):
    saldo = saldo * (1 + taxa_mensal) + aporte_mensal
    total_investido += aporte_mensal
    if mes % 12 == 0 or mes == meses:
        historico.append({
            "Ano": round(mes / 12, 1),
            "Total investido": round(total_investido, 2),
            "Montante estimado": round(saldo, 2),
        })

juros_ganhos = saldo - total_investido

c1, c2, c3 = st.columns(3)
c1.metric("Montante estimado", f"R$ {saldo:,.2f}")
c2.metric("Total investido", f"R$ {total_investido:,.2f}")
c3.metric("Juros ganhos", f"R$ {juros_ganhos:,.2f}")

df = pd.DataFrame(historico).set_index("Ano")
st.subheader("Evolução anual")
st.line_chart(df)
st.dataframe(df, use_container_width=True)

st.caption("Simulação ilustrativa, sem desconto de impostos, taxas ou inflação.")
