import webbrowser
from langchain.tools import tool

# This tool allows the agent to open a URL in the default web browser.
# It is used for tasks that require navigating to specific web pages.
@tool
def open_browser(url: str):
    """Open a URL in default browser"""
    webbrowser.open(url)
    return f"Opened {url}"
