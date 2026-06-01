# voice/speech_to_text.py
"""
Speech-to-Text Module
Converts voice input to text using Google Speech Recognition
"""

import speech_recognition as sr
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class SpeechToText:
    """Handle speech recognition and convert voice to text"""
    
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise on initialization
        with self.microphone as source:
            logger.info("Calibrating for ambient noise...")
            self.recognizer.adjust_for_ambient_noise(source, duration=1)
            logger.info("Calibration complete")
    
    def listen(self, timeout: int = 5, phrase_time_limit: int = 10) -> Optional[str]:
        """
        Listen to microphone and convert speech to text
        
        Args:
            timeout: Maximum time to wait for speech to start
            phrase_time_limit: Maximum time for the phrase
            
        Returns:
            Recognized text or None if failed
        """
        try:
            with self.microphone as source:
                logger.info("Listening...")
                # Adjust for ambient noise before each listen
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout,
                    phrase_time_limit=phrase_time_limit
                )
            
            logger.info("Processing speech...")
            
            # Try Google Speech Recognition with language hint
            try:
                text = self.recognizer.recognize_google(audio, language='en-US')
                logger.info(f"Recognized: {text}")
                return text
            except sr.UnknownValueError:
                # Try again with different settings
                logger.info("Trying alternative recognition...")
                text = self.recognizer.recognize_google(audio, show_all=False)
                logger.info(f"Recognized: {text}")
                return text
            
        except sr.WaitTimeoutError:
            logger.warning("Listening timed out - no speech detected")
            return None
        except sr.UnknownValueError:
            logger.warning("Could not understand audio - please speak clearly")
            return None
        except sr.RequestError as e:
            logger.error(f"Speech recognition service error: {e}")
            logger.error("Check your internet connection")
            return None
        except Exception as e:
            logger.error(f"Error in speech recognition: {e}")
            return None
    
    def listen_for_wake_word(self, wake_word: str = "jarvis") -> bool:
        """
        Listen for wake word in speech
        
        Args:
            wake_word: The wake word to detect
            
        Returns:
            True if wake word detected, False otherwise
        """
        text = self.listen(timeout=5, phrase_time_limit=3)
        if text:
            # Check if wake word is in the text
            text_lower = text.lower()
            wake_word_lower = wake_word.lower()
            
            # Log what was heard
            logger.info(f"Heard: '{text}' - Looking for: '{wake_word}'")
            
            # Check for wake word
            if wake_word_lower in text_lower:
                logger.info(f"✓ Wake word '{wake_word}' detected!")
                return True
            else:
                logger.info(f"✗ Wake word not found in '{text}'")
                return False
        return False
