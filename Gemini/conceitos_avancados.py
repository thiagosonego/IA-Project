import streamlit as st
import pandas as pd
import numpy as np

st.markdown("# Pagina Avançada ❄️")
st.sidebar.markdown("# Pagina Avançada ❄️")

if "counter" not in st.session_state:
    st.session_state.counter = 0

st.session_state.counter += 1

st.header(f"Essa pagina já carregou {st.session_state.counter} vezes.")
st.button("Recarregar")

if "df" not in st.session_state:
    st.session_state.df = pd.DataFrame(
        np.random.randn(20, 2),
        columns=["x", "y"]
    )

st.header("Escolha uma cor")
color = st.color_picker("Color", "#FF0000")
st.divider()
st.scatter_chart(st.session_state.df, x="x", y="y", color=color)

@st.cache_resource
def conexao():
    conn = st.connection("sqlserver", type="sql")
    df = conn.query("select [STATUS] as Status, Count(*) As Total from UniarpBolsas.INSCRICAO_UNIGRAT where ANO = '2025-2' and BOLSA = 'UNIVERSIDADE GRATUITA' GROUP BY [STATUS]")
    df_chart = df.set_index("Status")
    st.bar_chart(df_chart)

conexao()