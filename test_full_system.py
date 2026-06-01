#!/usr/bin/env python3
"""
Test the complete system with TTS and tool execution
"""

import os
from dotenv import load_dotenv
load_dotenv()

from main import VoiceAssistant

print("="*60)
print("Testing Complete Voice Assistant System")
print("="*60)

# Test 1: Initialize assistant
print("\n1. Testing initialization...")
try:
    assistant = VoiceAssistant(voice_enabled=True)
    print("✅ Assistant initialized")
except Exception as e:
    print(f"❌ Initialization failed: {e}")
    exit(1)

# Test 2: Test TTS directly
print("\n2. Testing TTS...")
try:
    assistant.speak("Testing text to speech")
    print("✅ TTS working")
except Exception as e:
    print(f"❌ TTS failed: {e}")

# Test 3: Test command processing
print("\n3. Testing command processing...")
try:
    response = assistant.process_command("What time is it?")
    print(f"Response: {response[:100]}...")
    print("✅ Command processing working")
except Exception as e:
    print(f"❌ Command processing failed: {e}")

# Test 4: Test speaking the response
print("\n4. Testing response speech...")
try:
    assistant.speak(response)
    print("✅ Response spoken")
except Exception as e:
    print(f"❌ Response speech failed: {e}")

# Test 5: Test tool execution
print("\n5. Testing tool execution (open browser)...")
try:
    response = assistant.process_command("Open google.com in browser")
    print(f"Response: {response[:100]}...")
    assistant.speak(response)
    print("✅ Tool execution working")
except Exception as e:
    print(f"❌ Tool execution failed: {e}")

print("\n" + "="*60)
print("✅ All tests completed!")
print("="*60)
