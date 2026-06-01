# voice/text_to_speech.py
"""
Text-to-Speech Module
Converts text to voice output
"""

import pyttsx3
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class TextToSpeech:
    """Handle text-to-speech conversion"""
    
    def __init__(self, rate: int = 175, volume: float = 0.9):
        """
        Initialize TTS engine
        
        Args:
            rate: Speech rate (words per minute)
            volume: Volume level (0.0 to 1.0)
        """
        try:
            self.engine = pyttsx3.init()
            self.engine.setProperty('rate', rate)
            self.engine.setProperty('volume', volume)
            
            # Try to set a better voice if available
            voices = self.engine.getProperty('voices')
            if voices:
                # Prefer female voice if available
                for voice in voices:
                    if 'female' in voice.name.lower() or 'samantha' in voice.name.lower():
                        self.engine.setProperty('voice', voice.id)
                        break
            
            logger.info("Text-to-Speech engine initialized")
        except Exception as e:
            logger.error(f"Failed to initialize TTS engine: {e}")
            self.engine = None
    
    def speak(self, text: str) -> bool:
        """
        Convert text to speech and play it
        
        Args:
            text: Text to speak
            
        Returns:
            True if successful, False otherwise
        """
        if not self.engine:
            logger.error("TTS engine not initialized")
            print(f"[TTS Error] {text}")
            return False
        
        try:
            # Limit text length for better speech
            if len(text) > 500:
                text = text[:500] + "... Response truncated for voice output."
            
            logger.info(f"Speaking: {text}")
            
            self.engine.say(text)
            self.engine.runAndWait()
            logger.info("TTS playback completed successfully")
            return True
        except Exception as e:
            logger.error(f"Error speaking text: {e}")
            print(f"[TTS Error] {text}")
            return False
    
    def stop(self):
        """Stop current speech"""
        if self.engine:
            try:
                self.engine.stop()
            except:
                pass
    
    def set_rate(self, rate: int):
        """Set speech rate"""
        if self.engine:
            self.engine.setProperty('rate', rate)
    
    def set_volume(self, volume: float):
        """Set volume (0.0 to 1.0)"""
        if self.engine:
            self.engine.setProperty('volume', volume)
