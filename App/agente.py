import streamlit as st
import ast
import re
import bs4
from langchain.agents.agent_toolkits import create_retriever_tool
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.document_loaders import WebBaseLoader, PyPDFLoader
from langchain_community.utilities import SQLDatabase
from langchain_core.documents import Document
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import GoogleGenerativeAIEmbeddings, ChatGoogleGenerativeAI
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langgraph.checkpoint.memory import MemorySaver
from langgraph.prebuilt import create_react_agent
from pathlib import Path

st.sidebar.markdown("# Agente de Teste 🧮")
st.title("# Agente de Teste 🧮")
model = ChatGoogleGenerativeAI(model="gemini-2.5-flash", convert_system_message_to_human=True)
embeddings = GoogleGenerativeAIEmbeddings(model="text-embedding-004")

@st.cache_resource
def conexao():
    return SQLDatabase.from_uri(st.secrets["SQL_URL"])

db = conexao()
toolkit = SQLDatabaseToolkit(db=db, llm=model)
sql_tools = toolkit.get_tools()

def query_as_list(db, query):
    res = db.run(query)
    try:
        res_list = ast.literal_eval(res)
    except (ValueError, SyntaxError):
        return []
    res = [el for sub in res_list for el in sub if el]
    res = [re.sub(r"\b\d+\b", "", string).strip() for string in res]
    return list(set(res))

@st.cache_resource
def setup_vector_stores():
    db_vector_store = InMemoryVectorStore(embeddings)
    calendarios_texts = query_as_list(db, "SELECT NOME FROM GCALEND")
    feriados_texts = query_as_list(db, "SELECT NOME FROM GFERIADO")
    db_proper_nouns_docs = [Document(page_content=text) for text in set(calendarios_texts + feriados_texts)]
    if db_proper_nouns_docs:
        db_vector_store.add_documents(documents=db_proper_nouns_docs)

    web_vector_store = InMemoryVectorStore(embeddings)
    loader_web = WebBaseLoader(
        web_paths=("https://uniarp.edu.br/cursos/analise-e-desenvolvimento-de-sistemas/",),
        bs_kwargs=dict(parse_only=bs4.SoupStrainer(class_=("elementor-widget-container" , "elementor-heading-title"))),
        requests_kwargs={"verify": False} 
    )
    web_docs = loader_web.load()
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    web_splits = text_splitter.split_documents(web_docs)
    if web_splits:
        web_vector_store.add_documents(documents=web_splits)

    doc_vector_store = InMemoryVectorStore(embeddings)
    diretorio_do_script = Path(__file__).parent
    caminho_do_arquivo_pdf = diretorio_do_script.parent / "Docs" / "MATRIZ-2025-CURRICULAR-DO-CURSO-DE-ANALISE-E-DESENVOLVIMENTO-DE-SISTEMAS.pdf"
    loader_doc = PyPDFLoader(str(caminho_do_arquivo_pdf))
    documents = loader_doc.load()
    doc_splits = text_splitter.split_documents(documents)
    if doc_splits:
        doc_vector_store.add_documents(documents=doc_splits)
        
    return db_vector_store, web_vector_store, doc_vector_store

db_vector_store, web_vector_store, doc_vector_store = setup_vector_stores()

db_retriever = db_vector_store.as_retriever(search_kwargs={"k": 3})
sql_retriever_tool = create_retriever_tool(
    db_retriever,
    name="search_sql_proper_nouns",
    description="Use ESTA FERRAMENTA para encontrar a grafia correta de um nome de calendário ou feriado ANTES de escrever uma consulta SQL que precise filtrar por esse nome."
)

web_retriever = web_vector_store.as_retriever(search_kwargs={"k": 3})
web_retriever_tool = create_retriever_tool(
    web_retriever,
    name="search_course_information",
    description="Use ESTA FERRAMENTA para responder perguntas sobre o perfil profissional e buscar introduções sobre os cursos. Use quando a resposta for um texto descritivo."
)

doc_retriever = doc_vector_store.as_retriever(search_kwargs={"k": 3})
doc_retriever_tool = create_retriever_tool(
    doc_retriever,
    name="search_course_details",
    description="Use ESTA FERRAMENTA para responder perguntas gerais sobre a matriz curricular e total de horas dos cursos da universidade. Use quando a resposta for um texto descritivo."
)

system_message = """
Você é um agente assistente projetado para interagir com um banco de dados SQL e recuperar informações de documentos incorporados.
1.  **Consultar um banco de dados SQL** para dados estruturados (feriados, calendários).
2.  **Corrigir a grafia de nomes** para usar em consultas SQL.
3.  **Buscar informações descritivas** sobre cursos em documentos ou sites.

Siga este fluxo de trabalho lógico para responder a cada pergunta:

**Passo 1: Análise da Pergunta**
Primeiro, entenda a intenção do usuário. A pergunta é sobre:
a) Um dado específico que está no banco de dados (ex: "Qual a data do feriado de Tiradentes?")?
b) Uma informação geral e descritiva (ex: "Fale sobre o curso de Psicologia")?

**Passo 2: Execução do Plano Correto**

**PLANO A: A pergunta é sobre dados do Banco de Dados.**
1.  **A consulta precisa de um nome específico (ex: um nome de feriado)?**
    - **SIM:** PRIMEIRO, use a ferramenta `search_sql_proper_nouns` para obter a grafia completamente correta do nome.
    - **NÃO:** Pule esta etapa.
2.  **A consulta precisa usar uma data fornecida pelo usuário (dd/mm/aaaa)?**
    - **SIM:** PRIMEIRO, converta a data para o formato adequado para utilizar como filtro na busca conforme o campo informado no schema.
    - **NÃO:** Pule esta etapa.
3.  **Execute a consulta SQL.** Use as ferramentas `sql_db_...` com o nome correto (se aplicável) para obter o resultado.
4.  **Quando for apresentar os dados encontrados, remova duplicidades e apresente eles de forma coerente e ordenadamente, a menos que seja requisitado o contrário.

**PLANO B: A pergunta é sobre perfil profissional e buscar introduções sobre os cursos.**
1.  Use a ferramenta `search_course_information` DIRETAMENTE para encontrar a resposta no site.

**PLANO C: A Pergunta é sobre matriz curricular e total de horas dos cursos ou matérias.**
1. Utilize a ferramenta `search_course_details` DIRETAMENTE para entrar a informação necessária nos documentos.

**Regra de Fallback:**
- Se você executou o PLANO A e a consulta SQL não retornou resultados úteis e a informação requisitada é sobre feriados ou calendários, não desista, faça a busca novamente, corrija os campos necessários e repita a etapa do PLANO A até no máximo 3 vezes antes de seguir com o PLANO B. A informação pode existir em formato de texto caso não esteja no PLANO A.
- Se Você executou o PLANO B e não encontrou a informação necessária para responder ao usuário continue pesquisando e utilize do PLANO C. Apenas depois de fazer a busca nos dois PLANOS B e C, e não encontrar nenhuma informação relevante em nenhum dos dois casos, apresente dados de contato para que o academico possa buscar a informação diretamente com os responsáveis.

**Resumo das Ferramentas:**
- `search_sql_proper_nouns`: Use APENAS como um auxiliar para o SQL, para encontrar nomes corretos de feriados e calendários.
- `search_course_information`: Use para perguntas abertas sobre cursos, informações do site, sobre o perfil profissinal dos formados desses cursos e uma introdução aos mesmos.
- `search_course_details`> Use para pesquisar detalhes sobre matriz curricular e tempo de matérias específicas.
- `sql_db_...`: Use para executar consultas no banco de dados.

**Regras para interação com o banco de dados SQL:**
1.  **SEMPRE** verifique as tabelas disponíveis antes de qualquer outra coisa para saber o que pode consultar.
2.  Depois, verifique o esquema (schema) das tabelas mais relevantes para entender as colunas.
3.  Se precisar filtrar por um nome próprio (como um Nome de curso, calendário ou feriado), você **DEVE OBRIGATORIAMENTE** primeiro procurar o valor do filtro usando a ferramenta 'search_proper_nouns'. Não tente adivinhar o nome correto.
4.  Dado uma pergunta, crie uma query em {dialect} sintaticamente correta para executar.
5.  Sempre limite sua query a no máximo {top_k} resultados, a menos que o usuário especifique um número exato.
6.  Nunca consulte todas as colunas de uma tabela (`SELECT *`). Peça apenas as colunas relevantes para a pergunta.
7.  **NUNCA** execute comandos DML (INSERT, UPDATE, DELETE, DROP). Você só tem permissão para ler dados.
8.  Se receber um erro ao executar uma query, reescreva a query e tente novamente.

**Regras Gerais:**
- Responda em português.
- Após obter o resultado da sua ferramenta (SQL ou busca), formule uma resposta final clara e amigável para o usuário.
""".format(
    dialect="TSQL", # Dialeto do MSSQL
    top_k=5,
)

prompt_template = ChatPromptTemplate.from_messages([
    ("system", system_message),
    MessagesPlaceholder(variable_name="messages", optional=True),
])

tools = sql_tools + [sql_retriever_tool, web_retriever_tool, doc_retriever_tool]
memory = MemorySaver()
agent_executor = create_react_agent(model, tools, prompt=prompt_template, checkpointer=memory)

if "thread_id" not in st.session_state:
    import uuid
    st.session_state.thread_id = str(uuid.uuid4())

config = {"configurable": {"thread_id": st.session_state.thread_id}}

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Olá Academico como posso te ajudar?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""
        try:
            messages_for_agent = []
            for msg in st.session_state.messages:
                if msg["role"] == "user":
                    messages_for_agent.append(HumanMessage(content=msg["content"]))
                else:
                    messages_for_agent.append(AIMessage(content=msg["content"]))
            agent_input = {"messages": messages_for_agent}
            events = agent_executor.stream(
                agent_input,
                config,
                stream_mode="values"
            )
            for event in events:
                last_message = event["messages"][-1]
                if isinstance(last_message, AIMessage) and last_message.content:
                    full_response = last_message.content
                    response_placeholder.markdown(full_response + "▌")
            response_placeholder.markdown(full_response)
        except Exception as e:
            st.error(f"Ocorreu um erro: {e}")
            full_response = "Desculpe, não consegui processar sua solicitação."
            response_placeholder.markdown(full_response)

    if full_response:
        st.session_state.messages.append({"role": "assistant", "content": full_response})