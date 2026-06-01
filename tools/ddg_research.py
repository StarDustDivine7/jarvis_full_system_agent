# tools/ddg_research.py
# DuckDuckGo research tool (LangChain 1.x compatible)

from ddgs import DDGS
from langchain_core.tools import tool


@tool
def ddg_research(query: str) -> str:
    """
    Research using DuckDuckGo.
    Returns top 5 result summaries.
    """

    results = []

    try:
        with DDGS() as ddgs:
            for r in ddgs.text(query, max_results=5):
                results.append(r.get("body", ""))

        if not results:
            return "No results found."

        return "\n\n".join(results)

    except Exception as e:
        return f"DuckDuckGo search error: {str(e)}"