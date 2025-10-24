Criar Secrets.toml
Criar pasta na rais .streamlit
Dentro criar arquivo secrets.toml
No arquivo colocar
OPENAI_API_KEY = ""
GEMINI_API_KEY = ""
LANGSMITH_API_KEY = ""
LANGSMITH_PROJECT = "gemini-test"
TAVILY_API_KEY = ""
SQL_URL = "mssql+pytds://usuario:senha@servidor/db"
[connections.sqlserver]
    url = "mssql+pytds://usuario:senha@servidor/db"
