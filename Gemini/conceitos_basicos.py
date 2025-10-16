import streamlit as st
import pandas as pd
import numpy as np
import time

st.markdown("# Pagina Inicial 🎈")
st.sidebar.markdown("# Pagina Inicial 🎈")

esquerda_coluna, direita_coluna = st.columns(2)
esquerda_coluna.button('Pressione!')
dataframe = pd.DataFrame(
    np.random.randn(10, 20),
    columns=('col %d' % i for i in range(20))
)

with direita_coluna:
    chosen = st.radio(
        'Chapeu Seletor',
        ("Grifinoria", "Corvinal", "Lufa-Lufa", "Soncerina")
    )
    st.write(f"Você está na casa {chosen}!")
    
    with st.expander("Tabela"):
        st.table(dataframe)
    
esquerda_coluna.dataframe(dataframe.style.highlight_max(axis=0))

chart_data = pd.DataFrame(
    np.random.randn(20, 3),
    columns=['a', 'b', 'c']
)

st.line_chart(chart_data)

map_data = pd.DataFrame(
    np.random.randn(1000, 2) / [50, 50] + [-26.77, -51],
    columns=['lat', 'lon']
)

st.map(map_data)

x = st.sidebar.slider('x')
st.sidebar.write(x, 'ao quadrado é', x * x)

st.text_input("Seu nome", key="name")

st.session_state.name

if st.checkbox('Mostrar DataFrame'):
    chart_data = pd.DataFrame(
        np.random.randn(20, 3),
        columns=['a', 'b', 'c']
    )

    chart_data

df = pd.DataFrame({
    'Primeira Coluna': [1, 2, 3, 4],
    'Segunda Coluna': [10, 20, 30, 40]
})

option = st.sidebar.selectbox(
    'Escolha um numero:',
    df['Primeira Coluna']
)

st.sidebar.write('Você selecionou: ', option)

'Começando um loading...'

ultima_iteracao = st.empty()
bar = st.progress(0)

for i in range(100):
    ultima_iteracao.text(f'Interação {i+1}')
    bar.progress(i+1)
    time.sleep(0.1)

'... finalizado o carregamento!'