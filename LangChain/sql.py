import streamlit as st
import ast
import re
from langchain.agents.agent_toolkits import create_retriever_tool
from langchain.chat_models import init_chat_model
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent

st.sidebar.markdown("# LangChain SQL Bot 🖥")
st.title("# LangChain SQL Bot 🖥")
model = init_chat_model("gemini-2.5-flash", model_provider="google_genai")
embeddings = GoogleGenerativeAIEmbeddings(model="text-embedding-004")
vector_store = InMemoryVectorStore(embeddings)

@st.cache_resource
def conexao():
    return SQLDatabase.from_uri(st.secrets["SQL_URL"])

db = conexao()
toolkit = SQLDatabaseToolkit(db=db, llm=model)
tools = toolkit.get_tools()

system_message = """
You are an agent designed to interact with a SQL database.
Given an input question, create a syntactically correct {dialect} query to run,
then look at the results of the query and return the answer. Unless the user
specifies a specific number of examples they wish to obtain, always limit your
query to at most {top_k} results.

You can order the results by a relevant column to return the most interesting
examples in the database. Never query for all the columns from a specific table,
only ask for the relevant columns given the question.

You MUST double check your query before executing it. If you get an error while
executing a query, rewrite the query and try again.

DO NOT make any DML statements (INSERT, UPDATE, DELETE, DROP etc.) to the
database.

To start you should ALWAYS look at the tables in the database to see what you
can query. Do NOT skip this step.

Then you should query the schema of the most relevant tables.
""".format(
    dialect="MSSQL",
    top_k=5,
)

def query_as_list(db, query):
    res = db.run(query)
    res = [el for sub in ast.literal_eval(res) for el in sub if el]
    res = [re.sub(r"\b\d+\b", "", string).strip() for string in res]
    return list(set(res))

@st.cache_resource
def set_vector_store():
    calendarios = query_as_list(db, "SELECT NOME FROM GCALEND")
    feriados = query_as_list(db, "SELECT NOME FROM GFERIADO")
    _ = vector_store.add_texts(calendarios + feriados)

set_vector_store()
retriever = vector_store.as_retriever(search_kwargs={"k": 5})

description = (
    "Use to look up values to filter on. Input is an approximate spelling "
    "of the proper noun, output is valid proper nouns. Use the noun most "
    "similar to the search."
)
retriever_tool = create_retriever_tool(
    retriever,
    name="search_proper_nouns",
    description=description,
)

suffix = (
    "If you need to filter on a proper noun like a Name, you must ALWAYS first look up "
    "the filter value using the 'search_proper_nouns' tool! Do not try to "
    "guess at the proper name - use this function to find similar ones."
)

system = f"{system_message}\n\n{suffix}"
tools.append(retriever_tool)
memory = MemorySaver()
config = {"configurable": {"thread_id": "1"}}
agent_executor = create_react_agent(model, tools, prompt=system, checkpointer=memory)

question = "Qual o mês com mais feriados em 2025?"

for event in agent_executor.stream(
    {"messages": [{"role": "user", "content": question}]},
    config,
    stream_mode="values"
):
    if "messages" in event:
        st.markdown(event["messages"][-1].content)

question = "Liste todos os feriados do mês mencionado anteriormente"

for event in agent_executor.stream(
    {"messages": [{"role": "user", "content": question}]},
    config,
    stream_mode="values"
):
    if "messages" in event:
        st.markdown(event["messages"][-1].content)

# placeholder = st.empty()
# response = ""
# question = "Qual o mês com mais feriados em 2025?"

# for step, metadata in agent_executor.stream(
#     {"messages": [{"role": "user", "content": question}]},
#     config,
#     stream_mode="messages"
# ):
#     if metadata.get("langgraph_node") == "agent" and hasattr(step, "content"):
#         response += step.content
#         placeholder.markdown(step.content)

# placeholder = st.empty()
# response = ""
# question = "Liste os feriados do mês mencionado anteriormente"

# for step, metadata in agent_executor.stream(
#     {"messages": [{"role": "user", "content": question}]},
#     config,
#     stream_mode="messages"
# ):
#     if metadata.get("langgraph_node") == "agent" and hasattr(step, "content"):
#         response += step.content
#         placeholder.markdown(step.content)