import streamlit as st
import google.generativeai as genai

st.sidebar.markdown("# Gemini Bot 👽")
st.title("# Gemini Bot 👽")

api_key = st.secrets["GEMINI_API_KEY"]
genai.configure(api_key=api_key)

def stream_generator(stream):
    for chunk in stream:
        yield chunk.text

if "gemini_model" not in st.session_state:
    st.session_state["gemini_model"] = 'gemini-1.5-flash-latest'

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Eai?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    model = genai.GenerativeModel(st.session_state["gemini_model"])
    with st.chat_message("model"):
        api_history = []
        for msg in st.session_state.messages[:-1]:
            role = "user" if msg["role"] == "user" else "model"
            api_history.append({"role": role, "parts": [msg["content"]]})
        try:
            chat = model.start_chat(history=api_history)
            response = st.write_stream(stream_generator(chat.send_message(prompt, stream=True)))
        except Exception as e:
            st.error(f"Ocorreu um erro ao gerar a resposta {e}")
            response = "Desculpe, não consegui processar sua solicitação."

    st.session_state.messages.append({"role": "model", "content": response})