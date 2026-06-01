#!/usr/bin/env python3
"""
Test Voice Components
Tests if speech recognition and text-to-speech are working
"""

import sys

print("🎤 Testing Voice Components\n")
print("="*60)

# Test 1: Text-to-Speech
print("\n1. Testing Text-to-Speech...")
try:
    import pyttsx3
    engine = pyttsx3.init()
    
    print("✓ TTS engine initialized")
    print("🔊 You should hear: 'Hello, this is a test'")
    
    engine.say("Hello, this is a test")
    engine.runAndWait()
    
    print("✓ TTS test complete")
    
except Exception as e:
    print(f"✗ TTS failed: {e}")
    sys.exit(1)

# Test 2: Speech Recognition
print("\n2. Testing Speech Recognition...")
try:
    import speech_recognition as sr
    
    r = sr.Recognizer()
    mic = sr.Microphone()
    
    print("✓ Speech recognition initialized")
    print("🎤 Speak now (you have 5 seconds):")
    
    with mic as source:
        r.adjust_for_ambient_noise(source, duration=1)
        audio = r.listen(source, timeout=5, phrase_time_limit=5)
    
    print("Processing...")
    text = r.recognize_google(audio)
    
    print(f"✓ Recognized: '{text}'")
    print(f"🔊 Repeating back: '{text}'")
    
    engine.say(f"You said: {text}")
    engine.runAndWait()
    
except sr.WaitTimeoutError:
    print("✗ No speech detected")
except sr.UnknownValueError:
    print("✗ Could not understand audio")
except Exception as e:
    print(f"✗ Speech recognition failed: {e}")

print("\n" + "="*60)
print("✅ Voice component test complete!")
print("\nIf you heard the voice and it recognized your speech,")
print("then voice mode should work in the main application.")
print("\nRun: python main.py --voice")
