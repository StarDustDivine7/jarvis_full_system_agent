import webbrowser
from langchain.tools import tool

@tool
def youtube(query: str):
    """Search YouTube and open results

    This tool enables the agent to search YouTube and open the results.
    It constructs a YouTube search URL based on the query and opens it in the browser.
    """
    url = f"https://www.youtube.com/results?search_query={query}"
    webbrowser.open(url)
    return "Opened YouTube search"
