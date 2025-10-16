import streamlit as st

st.sidebar.markdown("# LangChain Agent 🕵️")
st.title("# LangChain Agent 🕵️")

from langchain.chat_models import init_chat_model
from langchain_tavily import TavilySearch
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver

model = init_chat_model("gemini-2.5-flash", model_provider="google_genai")
search = TavilySearch(max_results=2)
tools = [search]
memory = MemorySaver()
config = {"configurable": {"thread_id": "abc123"}}
agent_executor = create_react_agent(model, tools, checkpointer=memory)

input_message = {"role": "user", "content": "Olá, você tem acesso ao Tavily?"}
response = agent_executor.invoke({"messages": [input_message]}, config=config)

for message in response["messages"]:
    st.markdown(message.content)

placeholder = st.empty()
response = ""
input_message = {"role": "user", "content": "Qual o clima em Caçador/SC Brasil atualmente?"}
st.markdown(input_message['content'])
for step, metadata in agent_executor.stream({"messages": [input_message]}, config, stream_mode="messages"):
    if metadata.get("langgraph_node") == "agent" and hasattr(step, "content"):
        response += step.content
        placeholder.markdown(step.content)

input_message = {"role": "user", "content": "Qual o clima em Caçador/SC Brasil para amanhã?"}
for step in agent_executor.stream({"messages": [input_message]}, config, stream_mode="values"):
    st.markdown(step["messages"][-1].content)