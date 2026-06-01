"""
Advanced Browser Control Tools
Allows the assistant to interact with web pages - click, scroll, navigate
"""

import pyautogui
import time
import logging
from langchain.tools import tool
from pynput.keyboard import Key, Controller

logger = logging.getLogger(__name__)
keyboard = Controller()

# Safety settings
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3


@tool
def click_on_screen(x: int, y: int):
    """
    Click at specific screen coordinates.
    Use this to click on buttons, links, or videos on the screen.
    
    Args:
        x: X coordinate on screen
        y: Y coordinate on screen
    
    Returns:
        Success message
    """
    try:
        pyautogui.click(x, y)
        return f"Clicked at position ({x}, {y})"
    except Exception as e:
        logger.error(f"Error clicking: {e}")
        return f"Failed to click: {str(e)}"


@tool
def scroll_page(direction: str, amount: int = 3):
    """
    Scroll the current web page up or down.
    
    Args:
        direction: 'up' or 'down'
        amount: Number of scroll units (default 3)
    
    Returns:
        Success message
    """
    try:
        scroll_amount = amount if direction.lower() == 'up' else -amount
        pyautogui.scroll(scroll_amount * 100)  # Multiply for more noticeable scroll
        return f"Scrolled {direction} by {amount} units"
    except Exception as e:
        logger.error(f"Error scrolling: {e}")
        return f"Failed to scroll: {str(e)}"


@tool
def press_key(key_name: str):
    """
    Press a keyboard key.
    Useful for: space (play/pause video), escape (exit fullscreen), 
    enter (confirm), tab (navigate), arrow keys (navigate)
    
    Args:
        key_name: Key to press (space, enter, escape, tab, up, down, left, right, backspace)
    
    Returns:
        Success message
    """
    try:
        key_map = {
            'space': ' ',
            'enter': 'enter',
            'escape': 'esc',
            'esc': 'esc',
            'tab': 'tab',
            'up': 'up',
            'down': 'down',
            'left': 'left',
            'right': 'right',
            'backspace': 'backspace',
            'delete': 'delete'
        }
        
        key = key_map.get(key_name.lower(), key_name.lower())
        pyautogui.press(key)
        return f"Pressed {key_name} key"
    except Exception as e:
        logger.error(f"Error pressing key: {e}")
        return f"Failed to press key: {str(e)}"


@tool
def type_text(text: str):
    """
    Type text on the keyboard.
    Use this to enter search queries, URLs, or any text input.
    
    Args:
        text: Text to type
    
    Returns:
        Success message
    """
    try:
        pyautogui.typewrite(text, interval=0.05)
        return f"Typed: {text}"
    except Exception as e:
        logger.error(f"Error typing: {e}")
        return f"Failed to type: {str(e)}"


@tool
def browser_back():
    """
    Go back in browser history.
    Use this when user doesn't like current page/video.
    
    Returns:
        Success message
    """
    try:
        # Use keyboard shortcut for browser back
        pyautogui.hotkey('command', '[')  # macOS
        return "Went back in browser"
    except Exception as e:
        try:
            # Try Alt+Left for Linux/Windows
            pyautogui.hotkey('alt', 'left')
            return "Went back in browser"
        except:
            logger.error(f"Error going back: {e}")
            return f"Failed to go back: {str(e)}"


@tool
def browser_forward():
    """
    Go forward in browser history.
    
    Returns:
        Success message
    """
    try:
        pyautogui.hotkey('command', ']')  # macOS
        return "Went forward in browser"
    except Exception as e:
        try:
            pyautogui.hotkey('alt', 'right')  # Linux/Windows
            return "Went forward in browser"
        except:
            logger.error(f"Error going forward: {e}")
            return f"Failed to go forward: {str(e)}"


@tool
def refresh_page():
    """
    Refresh the current web page.
    
    Returns:
        Success message
    """
    try:
        pyautogui.hotkey('command', 'r')  # macOS
        return "Refreshed page"
    except Exception as e:
        try:
            pyautogui.hotkey('ctrl', 'r')  # Linux/Windows
            return "Refreshed page"
        except:
            logger.error(f"Error refreshing: {e}")
            return f"Failed to refresh: {str(e)}"


@tool
def new_tab():
    """
    Open a new browser tab.
    
    Returns:
        Success message
    """
    try:
        pyautogui.hotkey('command', 't')  # macOS
        return "Opened new tab"
    except Exception as e:
        try:
            pyautogui.hotkey('ctrl', 't')  # Linux/Windows
            return "Opened new tab"
        except:
            logger.error(f"Error opening tab: {e}")
            return f"Failed to open tab: {str(e)}"


@tool
def close_tab():
    """
    Close the current browser tab.
    
    Returns:
        Success message
    """
    try:
        pyautogui.hotkey('command', 'w')  # macOS
        return "Closed tab"
    except Exception as e:
        try:
            pyautogui.hotkey('ctrl', 'w')  # Linux/Windows
            return "Closed tab"
        except:
            logger.error(f"Error closing tab: {e}")
            return f"Failed to close tab: {str(e)}"


@tool
def get_screen_size():
    """
    Get the screen dimensions.
    Useful for calculating click positions.
    
    Returns:
        Screen width and height
    """
    try:
        width, height = pyautogui.size()
        return f"Screen size: {width}x{height} pixels"
    except Exception as e:
        logger.error(f"Error getting screen size: {e}")
        return f"Failed to get screen size: {str(e)}"


@tool
def find_and_click_image(image_description: str):
    """
    Find and click on an element by description.
    Note: This is a simplified version. For production, use computer vision.
    
    Args:
        image_description: Description of what to click (e.g., "play button", "first video")
    
    Returns:
        Success message
    """
    # This is a placeholder - in production you'd use:
    # - pyautogui.locateOnScreen() with template images
    # - OCR to find text
    # - Computer vision to identify elements
    
    # For now, provide guidance
    return f"To click on '{image_description}', please provide specific coordinates or use click_on_screen tool"


@tool
def youtube_play_first_video():
    """
    Click on the first video in YouTube search results.
    Assumes YouTube search page is open.
    
    Returns:
        Success message
    """
    try:
        # Get screen size
        width, height = pyautogui.size()
        
        # First video is typically around 20% from top, 30% from left
        # This is an approximation and may need adjustment
        x = int(width * 0.3)
        y = int(height * 0.25)
        
        pyautogui.click(x, y)
        time.sleep(0.5)
        
        return f"Clicked on first video at approximate position ({x}, {y})"
    except Exception as e:
        logger.error(f"Error clicking first video: {e}")
        return f"Failed to click first video: {str(e)}"


@tool
def youtube_play_pause():
    """
    Play or pause the current YouTube video.
    Works when video is in focus.
    
    Returns:
        Success message
    """
    try:
        # Space bar toggles play/pause on YouTube
        pyautogui.press('space')
        return "Toggled play/pause"
    except Exception as e:
        logger.error(f"Error toggling play/pause: {e}")
        return f"Failed to toggle play/pause: {str(e)}"


@tool
def youtube_next_video():
    """
    Skip to next video in YouTube playlist or autoplay.
    
    Returns:
        Success message
    """
    try:
        # Shift+N skips to next video on YouTube
        pyautogui.hotkey('shift', 'n')
        return "Skipped to next video"
    except Exception as e:
        logger.error(f"Error skipping video: {e}")
        return f"Failed to skip video: {str(e)}"


@tool
def youtube_previous_video():
    """
    Go back to previous video.
    
    Returns:
        Success message
    """
    try:
        # Shift+P goes to previous video on YouTube
        pyautogui.hotkey('shift', 'p')
        return "Went to previous video"
    except Exception as e:
        logger.error(f"Error going to previous video: {e}")
        return f"Failed to go to previous video: {str(e)}"


@tool
def youtube_fullscreen():
    """
    Toggle fullscreen mode for YouTube video.
    
    Returns:
        Success message
    """
    try:
        # F key toggles fullscreen on YouTube
        pyautogui.press('f')
        return "Toggled fullscreen"
    except Exception as e:
        logger.error(f"Error toggling fullscreen: {e}")
        return f"Failed to toggle fullscreen: {str(e)}"


@tool
def youtube_volume_up():
    """
    Increase YouTube video volume.
    
    Returns:
        Success message
    """
    try:
        # Up arrow increases volume on YouTube
        pyautogui.press('up')
        return "Increased volume"
    except Exception as e:
        logger.error(f"Error increasing volume: {e}")
        return f"Failed to increase volume: {str(e)}"


@tool
def youtube_volume_down():
    """
    Decrease YouTube video volume.
    
    Returns:
        Success message
    """
    try:
        # Down arrow decreases volume on YouTube
        pyautogui.press('down')
        return "Decreased volume"
    except Exception as e:
        logger.error(f"Error decreasing volume: {e}")
        return f"Failed to decrease volume: {str(e)}"
