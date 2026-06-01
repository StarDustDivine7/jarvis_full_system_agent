"""
Mouse and Cursor Control Tool
Allows the assistant to control mouse movements and clicks
"""

import pyautogui
import logging
from langchain.tools import tool

logger = logging.getLogger(__name__)

# Safety settings
pyautogui.FAILSAFE = True  # Move mouse to corner to abort
pyautogui.PAUSE = 0.5  # Pause between actions

@tool
def move_mouse(x: int, y: int):
    """
    Move mouse to specific coordinates.
    
    Args:
        x: X coordinate
        y: Y coordinate
    
    Returns:
        Success message
    """
    try:
        pyautogui.moveTo(x, y, duration=0.5)
        return f"Moved mouse to ({x}, {y})"
    except Exception as e:
        logger.error(f"Error moving mouse: {e}")
        return f"Failed to move mouse: {str(e)}"

@tool
def click_mouse(button: str = "left"):
    """
    Click mouse button at current position.
    
    Args:
        button: Mouse button to click ('left', 'right', 'middle')
    
    Returns:
        Success message
    """
    try:
        if button.lower() == "left":
            pyautogui.click()
        elif button.lower() == "right":
            pyautogui.rightClick()
        elif button.lower() == "middle":
            pyautogui.middleClick()
        else:
            return f"Invalid button: {button}"
        
        return f"Clicked {button} mouse button"
    except Exception as e:
        logger.error(f"Error clicking mouse: {e}")
        return f"Failed to click mouse: {str(e)}"

@tool
def double_click():
    """Double click at current mouse position"""
    try:
        pyautogui.doubleClick()
        return "Double clicked"
    except Exception as e:
        logger.error(f"Error double clicking: {e}")
        return f"Failed to double click: {str(e)}"

@tool
def scroll_mouse(amount: int):
    """
    Scroll mouse wheel.
    
    Args:
        amount: Positive for up, negative for down
    
    Returns:
        Success message
    """
    try:
        pyautogui.scroll(amount)
        direction = "up" if amount > 0 else "down"
        return f"Scrolled {direction} by {abs(amount)}"
    except Exception as e:
        logger.error(f"Error scrolling: {e}")
        return f"Failed to scroll: {str(e)}"

@tool
def get_mouse_position():
    """Get current mouse position"""
    try:
        x, y = pyautogui.position()
        return f"Mouse position: ({x}, {y})"
    except Exception as e:
        logger.error(f"Error getting mouse position: {e}")
        return f"Failed to get mouse position: {str(e)}"

@tool
def drag_mouse(x: int, y: int):
    """
    Drag mouse to coordinates (hold left button).
    
    Args:
        x: Target X coordinate
        y: Target Y coordinate
    
    Returns:
        Success message
    """
    try:
        pyautogui.dragTo(x, y, duration=0.5)
        return f"Dragged mouse to ({x}, {y})"
    except Exception as e:
        logger.error(f"Error dragging mouse: {e}")
        return f"Failed to drag mouse: {str(e)}"
