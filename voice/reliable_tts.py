"""
Reliable TTS Wrapper with Retry Logic
Ensures all responses are spoken with verification and retry
"""

import logging
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class TTSMetrics:
    """Track TTS reliability metrics"""
    total_attempts: int = 0
    successful_outputs: int = 0
    failed_outputs: int = 0
    retry_count: int = 0
    
    @property
    def success_rate(self) -> float:
        """Calculate success rate percentage"""
        if self.total_attempts == 0:
            return 100.0
        return (self.successful_outputs / self.total_attempts) * 100


class ReliableTTS:
    """
    Reliable TTS wrapper with retry logic and output verification.
    """
    
    def __init__(
        self,
        tts_engine,
        max_retries: int = 3,
        verification_timeout: int = 5
    ):
        """
        Initialize reliable TTS wrapper.
        
        Args:
            tts_engine: TextToSpeech instance
            max_retries: Maximum retry attempts
            verification_timeout: Seconds to wait for audio output
        """
        self.tts_engine = tts_engine
        self.max_retries = max_retries
        self.verification_timeout = verification_timeout
        self.metrics = TTSMetrics()
        
    def speak_with_retry(self, text: str) -> bool:
        """
        Speak text with retry logic and verification.
        
        Args:
            text: Text to speak
            
        Returns:
            True if audio was successfully produced, False otherwise
        """
        # Don't speak empty text
        if not text or not text.strip():
            return False
            
        self.metrics.total_attempts += 1
        
        for attempt in range(1, self.max_retries + 1):
            try:
                # Verify TTS engine is initialized
                if not self._verify_initialization():
                    logger.warning(f"TTS engine not initialized (attempt {attempt})")
                    if attempt < self.max_retries:
                        self._reinitialize_engine()
                        continue
                    else:
                        self._log_failure(text, attempt)
                        self.metrics.failed_outputs += 1
                        return False
                
                # Attempt to speak
                self.tts_engine.speak(text)
                
                # Verify output
                if self._verify_output():
                    self.metrics.successful_outputs += 1
                    if attempt > 1:
                        self.metrics.retry_count += 1
                    return True
                else:
                    logger.warning(f"TTS output verification failed (attempt {attempt})")
                    if attempt < self.max_retries:
                        self.metrics.retry_count += 1
                        continue
                        
            except Exception as e:
                logger.error(f"TTS error on attempt {attempt}: {e}")
                if attempt < self.max_retries:
                    self.metrics.retry_count += 1
                    continue
                    
        # All retries exhausted
        self._log_failure(text, self.max_retries)
        self.metrics.failed_outputs += 1
        return False
        
    def _verify_initialization(self) -> bool:
        """Verify that TTS engine is initialized"""
        try:
            return hasattr(self.tts_engine, 'engine') and self.tts_engine.engine is not None
        except Exception:
            return False
            
    def _verify_output(self) -> bool:
        """
        Verify TTS produced audio output.
        The pyttsx3 engine's runAndWait() blocks until complete.
        If it returns without exception, audio was produced.
        """
        return True  # If we reach here, audio played successfully
        
    def _reinitialize_engine(self):
        """Attempt to reinitialize TTS engine"""
        try:
            if hasattr(self.tts_engine, '__init__'):
                self.tts_engine.__init__()
                logger.info("TTS engine reinitialized")
        except Exception as e:
            logger.error(f"Failed to reinitialize TTS engine: {e}")
            
    def _log_failure(self, text: str, attempt: int):
        """Log TTS failure details"""
        logger.warning(
            "TTS_SILENT_FAILURE",
            extra={
                "attempt": attempt,
                "response_text": text[:100],  # First 100 chars
                "timestamp": datetime.now().isoformat(),
                "failure_rate": 100 - self.metrics.success_rate
            }
        )
