from crewai_tools import SerperDevTool

# Reads SERPER_API_KEY from the environment, which is populated from .env
# (bootstrap.py) or .streamlit/secrets.toml (streamlit_app.py).
search_tool = SerperDevTool()
