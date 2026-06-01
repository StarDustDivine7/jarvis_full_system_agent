"""
Continuous Listening Module
Keeps listening for commands for a specified duration after wake word
"""

import speech_recognition as sr
import logging
import time
from typing import Optional, Callable
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class ContinuousListener:
    """
    Continuous listening mode that stays active for a duration after wake word.
    Handles background noise and multiple commands in sequence.
    """
    
    def __init__(
        self,
        listen_duration: int = 300,  # 5 minutes default
        ambient_duration: int = 2,
        phrase_time_limit: int = 10,
        timeout: int = 5
    ):
        """
        Initialize continuous listener.
        
        Args:
            listen_duration: Seconds to stay active after wake word (default 5 min)
            ambient_duration: Seconds to calibrate for ambient noise
            phrase_time_limit: Max seconds for a single phrase
            timeout: Seconds to wait for speech
        """
        self.listen_duration = listen_duration
        self.ambient_duration = ambient_duration
        self.phrase_time_limit = phrase_time_limit
        self.timeout = timeout
        
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        
        # Adjust for ambient noise
        logger.info("Calibrating for ambient noise...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=ambient_duration)
        logger.info("Calibration complete")
        
        # Improve recognition settings
        self.recognizer.energy_threshold = 4000  # Higher threshold for better noise handling
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8  # Shorter pause detection
        
    def listen_for_wake_word(self, wake_word: str) -> bool:
        """
        Listen for wake word.
        
        Args:
            wake_word: Wake word to detect
            
        Returns:
            True if wake word detected
        """
        try:
            with self.microphone as source:
                logger.info("Listening for wake word...")
                audio = self.recognizer.listen(
                    source,
                    timeout=None,  # Wait indefinitely
                    phrase_time_limit=3
                )
                
            # Try to recognize
            try:
                text = self.recognizer.recognize_google(audio).lower()
                logger.info(f"Heard: {text}")
                
                if wake_word.lower() in text:
                    logger.info(f"Wake word '{wake_word}' detected!")
                    return True
                    
            except sr.UnknownValueError:
                pass  # Couldn't understand, keep listening
            except sr.RequestError as e:
                logger.error(f"Recognition service error: {e}")
                
        except Exception as e:
            logger.error(f"Error listening for wake word: {e}")
            
        return False
    
    def listen_continuous(
        self,
        command_callback: Callable[[str], None],
        status_callback: Optional[Callable[[str], None]] = None
    ):
        """
        Enter continuous listening mode.
        Stays active for listen_duration seconds, processing multiple commands.
        
        Args:
            command_callback: Function to call with each recognized command
            status_callback: Optional function to call with status updates
        """
        end_time = datetime.now() + timedelta(seconds=self.listen_duration)
        logger.info(f"Entering continuous listening mode for {self.listen_duration} seconds")
        
        if status_callback:
            status_callback(f"I'm listening for the next {self.listen_duration // 60} minutes")
        
        command_count = 0
        
        while datetime.now() < end_time:
            try:
                remaining = int((end_time - datetime.now()).total_seconds())
                if remaining <= 0:
                    break
                
                # Listen for command
                with self.microphone as source:
                    # Quick ambient adjustment
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    
                    logger.info(f"Listening... ({remaining}s remaining)")
                    
                    try:
                        audio = self.recognizer.listen(
                            source,
                            timeout=self.timeout,
                            phrase_time_limit=self.phrase_time_limit
                        )
                    except sr.WaitTimeoutError:
                        # No speech detected, continue listening
                        continue
                
                # Recognize speech
                try:
                    text = self.recognizer.recognize_google(audio)
                    logger.info(f"Recognized: {text}")
                    
                    if text and text.strip():
                        command_count += 1
                        
                        # Check for exit commands
                        if any(word in text.lower() for word in ['goodbye', 'bye', 'exit', 'stop listening']):
                            logger.info("Exit command detected")
                            if status_callback:
                                status_callback("Goodbye!")
                            break
                        
                        # Process command
                        command_callback(text)
                        
                except sr.UnknownValueError:
                    logger.debug("Could not understand audio")
                    # Don't notify user for every failed recognition
                    continue
                    
                except sr.RequestError as e:
                    logger.error(f"Recognition service error: {e}")
                    if status_callback:
                        status_callback("Speech recognition service error")
                    time.sleep(2)  # Wait before retrying
                    
            except KeyboardInterrupt:
                logger.info("Interrupted by user")
                break
            except Exception as e:
                logger.error(f"Error in continuous listening: {e}")
                time.sleep(1)  # Prevent rapid error loops
        
        logger.info(f"Continuous listening ended. Processed {command_count} commands")
        if status_callback:
            status_callback("Listening session ended")
    
    def listen_once(self, timeout: Optional[int] = None) -> Optional[str]:
        """
        Listen for a single command.
        
        Args:
            timeout: Optional timeout in seconds
            
        Returns:
            Recognized text or None
        """
        try:
            with self.microphone as source:
                # Quick ambient adjustment
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                logger.info("Listening for command...")
                audio = self.recognizer.listen(
                    source,
                    timeout=timeout or self.timeout,
                    phrase_time_limit=self.phrase_time_limit
                )
            
            # Recognize
            text = self.recognizer.recognize_google(audio)
            logger.info(f"Recognized: {text}")
            return text
            
        except sr.WaitTimeoutError:
            logger.warning("Listening timeout")
            return None
        except sr.UnknownValueError:
            logger.warning("Could not understand audio")
            return None
        except sr.RequestError as e:
            logger.error(f"Recognition service error: {e}")
            return None
        except Exception as e:
            logger.error(f"Error listening: {e}")
            return None
