import requests
from langchain.tools import tool

@tool
def get_location() -> str:
    """Get current approximate location by IP.

    This tool retrieves the user's approximate location based on their IP address.
    It uses an external API to fetch location data.
    """
    try:
        res = requests.get("https://ipinfo.io/json").json()
        return f"{res.get('city')}, {res.get('region')}, {res.get('country')}"
    except:
        return "Unable to detect location"
