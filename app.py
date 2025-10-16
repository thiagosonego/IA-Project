import streamlit as st
import os

if not os.environ.get("GOOGLE_API_KEY"):
    os.environ["GOOGLE_API_KEY"] = st.secrets["GEMINI_API_KEY"]
if "TAVILY_API_KEY" not in os.environ:
    os.environ["TAVILY_API_KEY"] = st.secrets["TAVILY_API_KEY"]
if "LANGSMITH_API_KEY" not in os.environ:
    os.environ["LANGSMITH_API_KEY"] = st.secrets["LANGSMITH_API_KEY"]
if "LANGSMITH_PROJECT" not in os.environ:
    os.environ["LANGSMITH_PROJECT"] = st.secrets["LANGSMITH_PROJECT"]
if "LANGSMITH_TRACING" not in os.environ:
    os.environ["LANGSMITH_TRACING"] = "true"

main_page = st.Page("Gemini/conceitos_basicos.py", title="Pagina Inicial", icon="🎈")
page_2 = st.Page("Gemini/conceitos_avancados.py", title="Pagina Avançada", icon="❄️")
page_3 = st.Page("Gemini/echo_bot.py", title="Echo Bot", icon="👤")
page_4 = st.Page("Gemini/chat_bot.py", title="Chat Bot", icon="👥")
page_5 = st.Page("Gemini/gemini_bot.py", title="Gemini Bot", icon="👽")
page_6 = st.Page("LangChain/langchain.py", title="LangChain Bot", icon="⛓️")
page_7 = st.Page("LangChain/langgraph_basico.py", title="LangGraph Bot Basico", icon="📊")
page_8 = st.Page("LangChain/langagent.py", title="LangChain Agent", icon="🕵️")
page_9 = st.Page("LangChain/langgraph_avancado.py", title="LangGraph Bot Avançado", icon="📈")
page_10 = st.Page("LangChain/rag.py", title="LangChain RAG Bot", icon="📚")
page_11 = st.Page("LangChain/sql.py", title="LangChain SQL Bot", icon="🖥")
page_12 = st.Page("App/agente.py", title="Teste de Agente IA", icon="🧮")

pg = st.navigation([main_page, page_2, page_3, page_4, page_5, page_6, page_7, page_8, page_9, page_10, page_11, page_12])

pg.run()