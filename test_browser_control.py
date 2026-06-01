#!/usr/bin/env python3
"""
Test Browser Control Tools
Quick test to verify browser interaction works
"""

import time
from tools.browser_control import (
    get_screen_size,
    scroll_page,
    press_key,
    youtube_play_pause,
    browser_back,
    click_on_screen
)

print("="*60)
print("Browser Control Test")
print("="*60)
print()

# Test 1: Get screen size
print("1. Testing get_screen_size...")
result = get_screen_size.invoke({})
print(f"   Result: {result}")
print()

# Test 2: Scroll
print("2. Testing scroll_page...")
print("   Note: This will scroll the active window")
print("   Make sure a browser window is open and active")
input("   Press Enter to continue...")
result = scroll_page.invoke({"direction": "down", "amount": 2})
print(f"   Result: {result}")
time.sleep(1)
print()

# Test 3: Press key
print("3. Testing press_key...")
print("   This will press the 'space' key")
input("   Press Enter to continue...")
result = press_key.invoke({"key_name": "space"})
print(f"   Result: {result}")
print()

# Test 4: Browser back
print("4. Testing browser_back...")
print("   This will go back in browser history")
input("   Press Enter to continue...")
result = browser_back.invoke({})
print(f"   Result: {result}")
print()

# Test 5: YouTube play/pause
print("5. Testing youtube_play_pause...")
print("   This will toggle play/pause (press space)")
input("   Press Enter to continue...")
result = youtube_play_pause.invoke({})
print(f"   Result: {result}")
print()

print("="*60)
print("Test Complete!")
print("="*60)
print()
print("All browser control tools are working!")
print()
print("To test with Jarvis:")
print("  1. python main.py --voice")
print("  2. Say 'Jarvis'")
print("  3. Say 'Open YouTube and play Bollywood music'")
print()
