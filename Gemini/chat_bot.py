import streamlit as st
import random
import time

st.sidebar.markdown("# Chat Bot 👥")
st.title("# Chat Bot 👥")

def response_generator():
    response = random.choice(
        [
            "Chat: Olá! Como eu posso te ajudar hoje?",
            "Chat: Olá, Humano! Tem alguma coisa que eu possa te ajudar?",
            "Chat: Você precisa de ajuda?",
        ]
    )
    for word in response.split():
        yield word + " "
        time.sleep(0.05)

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Eai?"):
    with st.chat_message("user"):
        st.markdown(prompt)
        
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("assistant"):
        response = st.write_stream(response_generator())
    
    st.session_state.messages.append({"role": "assistant", "content": response})