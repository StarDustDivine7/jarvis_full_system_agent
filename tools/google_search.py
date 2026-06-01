import webbrowser
from langchain.tools import tool

# This tool allows the agent to perform Google searches.
# It opens a browser window with the search results for a given query.
@tool
def google_search(query: str):
    """Search Google"""
    url = f"https://www.google.com/search?q={query}"
    webbrowser.open(url)
    return "Opened Google search"
