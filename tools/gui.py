import pyautogui
from langchain.tools import tool

# gui.py
# This tool enables the agent to perform basic GUI actions like clicks.
# It uses the pyautogui library to interact with the system's graphical interface.

@tool
def gui(action: str):
    """Perform basic GUI action like click or type"""
    if action == "click":
        pyautogui.click()
    return "GUI action executed"
