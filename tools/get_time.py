from langchain.tools import tool
from datetime import datetime

@tool
def get_time() -> str:
    """Get current system time.

    This tool fetches the current system time.
    It provides the agent with the ability to report the current date and time.
    """
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
