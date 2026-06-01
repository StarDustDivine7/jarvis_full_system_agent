import webbrowser
from langchain.tools import tool

# This tool enables the agent to send WhatsApp messages.
# It constructs a WhatsApp message link and opens it in the browser.
@tool
def send_whatsapp(phone_and_message: str) -> str:
    """Send WhatsApp message using web. Input should be a string in the format 'phone,message'."""
    try:
        phone, message = phone_and_message.split(",", 1)
        url = f"https://wa.me/{phone}?text={message}"
        webbrowser.open(url)
        return "Opened WhatsApp message link"
    except ValueError:
        return "Invalid input format. Use 'phone,message'."
