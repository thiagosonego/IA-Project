import streamlit as st
import os

st.sidebar.markdown("# LangChain Bot ⛓️")
st.title("# LangChain Bot ⛓️")

if not os.environ.get("GOOGLE_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = st.secrets["GEMINI_API_KEY"]
if "LANGSMITH_API_KEY" not in os.environ:
    os.environ["LANGSMITH_API_KEY"] = st.secrets["LANGSMITH_API_KEY"]
if "LANGSMITH_PROJECT" not in os.environ:
    os.environ["LANGSMITH_PROJECT"] = st.secrets["LANGSMITH_PROJECT"]
if "LANGSMITH_TRACING" not in os.environ:
    os.environ["LANGSMITH_TRACING"] = "true"

from langchain.chat_models import init_chat_model
model = init_chat_model("gemini-2.5-flash", model_provider="google_genai")

from langchain_core.messages import HumanMessage, SystemMessage

messages = [
    SystemMessage(content="Translate the following from English into Portugues of Brazil"),
    HumanMessage(content="hi!"),
]

from langchain_core.prompts import ChatPromptTemplate

system_template = "Translate the following from English into {language}"

prompt_template = ChatPromptTemplate.from_messages(
    [("system", system_template), ("user", "{text}")]
)

prompt = prompt_template.invoke({"language": "PT-BR", "text": "hi!"})
prompt.to_messages()

st.markdown(model.invoke(messages)) # messages/prompt
for token in model.stream(messages): # messages/prompt
    st.markdown(token.content)

response = model.invoke(prompt)
st.markdown(response.content)
