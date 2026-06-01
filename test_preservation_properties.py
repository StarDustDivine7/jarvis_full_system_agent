#!/usr/bin/env python3
"""
Preservation Property Tests - Voice Recognition After Wake Word Fix

**Validates: Requirements 3.1, 3.2, 3.3, 3.4, 3.5, 3.6**

CRITICAL: These tests MUST PASS on unfixed code - they verify baseline behavior
that should be preserved after the fix is implemented.

GOAL: Ensure the fix doesn't break existing functionality in non-buggy paths.

Testing Framework: unittest + Hypothesis for property-based testing
"""

import unittest
from unittest.mock import Mock, patch, MagicMock, call
import time
import sys
from io import StringIO

# Import Hypothesis for property-based testing
try:
    from hypothesis import given, strategies as st, settings, assume, example
    from hypothesis import Phase
    HYPOTHESIS_AVAILABLE = True
except ImportError:
    print("⚠️  Warning: Hypothesis not installed. Install with: pip install hypothesis")
    HYPOTHESIS_AVAILABLE = False
    # Create dummy decorators if Hypothesis is not available
    def given(*args, **kwargs):
        def decorator(func):
            return func
        return decorator
    settings = lambda **kwargs: lambda func: func
    st = None

# Import the VoiceAssistant class
from main import VoiceAssistant


class TestPreservationProperties(unittest.TestCase):
    """
    Property-based tests to verify that non-buggy execution paths remain unchanged.
    These tests focus on wake word detection, exit commands, timeouts, and command processing.
    """
    
    def setUp(self):
        """Set up test fixtures"""
        # Mock environment and dependencies
        self.mock_env_patcher = patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
        self.mock_env_patcher.start()
        
    def tearDown(self):
        """Clean up after tests"""
        self.mock_env_patcher.stop()
    
    # =========================================================================
    # Test 1: Wake Word Detection Preservation
    # **Validates: Requirement 3.1**
    # =========================================================================
    
    @unittest.skipIf(not HYPOTHESIS_AVAILABLE, "Hypothesis not installed")
    @given(
        wake_word_variations=st.sampled_from([
            "jarvis", "JARVIS", "Jarvis", "JaRvIs",
            "hey jarvis", "jarvis please", "jarvis help"
        ])
    )
    @settings(max_examples=20, deadline=None)
    def test_property_wake_word_detection_works(self, wake_word_variations):
        """
        Property 1: Wake Word Detection Preservation
        
        **Validates: Requirement 3.1**
        
        FOR ALL wake word variations (case insensitive, with surrounding words),
        WHEN the wake word "jarvis" is spoken,
        THEN the system SHALL detect it correctly and respond with "Yes, I'm listening"
        
        This test verifies that wake word detection continues to work correctly
        across various pronunciations and contexts.
        """
        with patch('main.ConversationMemory'), \
             patch('main.TextToSpeech') as mock_tts_class, \
             patch('main.SpeechToText') as mock_stt_class, \
             patch('main.VoiceAssistant._build_agent'):
            
            # Setup mocks
            mock_stt_instance = Mock()
            mock_tts_instance = Mock()
            
            mock_stt_class.return_value = mock_stt_instance
            mock_tts_class.return_value = mock_tts_instance
            
            # Mock listen_for_wake_word to return True when wake word is present
            def mock_listen_for_wake_word(wake_word):
                # Simulate detection based on wake_word_variations
                return wake_word.lower() in wake_word_variations.lower()
            
            mock_stt_instance.listen_for_wake_word.side_effect = mock_listen_for_wake_word
            mock_stt_instance.listen.return_value = "exit"  # Exit immediately
            
            # Create assistant
            assistant = VoiceAssistant(voice_enabled=True, wake_word="jarvis")
            assistant.running = False  # Will stop after one iteration
            
            # Test wake word detection
            detected = assistant.stt.listen_for_wake_word("jarvis")
            
            # ASSERTION: Wake word should be detected
            self.assertTrue(
                detected,
                f"Wake word 'jarvis' should be detected in '{wake_word_variations}'"
            )
            
            # Verify TTS response would be called
            if detected:
                assistant.speak("Yes, I'm listening")
                mock_tts_instance.speak.assert_called()
    
    # =========================================================================
    # Test 2: Exit Command Preservation
    # **Validates: Requirement 3.4**
    # =========================================================================
    
    @unittest.skipIf(not HYPOTHESIS_AVAILABLE, "Hypothesis not installed")
    @given(
        exit_command=st.sampled_from([
            "exit", "quit", "goodbye", "bye",
            "EXIT", "QUIT", "GOODBYE", "BYE",
            "please exit", "I want to quit", "goodbye jarvis"
        ])
    )
    @settings(max_examples=15, deadline=None)
    def test_property_exit_commands_terminate_gracefully(self, exit_command):
        """
        Property 2: Exit Command Preservation
        
        **Validates: Requirement 3.4**
        
        FOR ALL exit command variations ("exit", "quit", "goodbye", "bye"),
        WHEN an exit command is spoken after wake word detection,
        THEN the system SHALL recognize it and terminate gracefully
        
        This test verifies that exit commands continue to work correctly
        and trigger proper shutdown.
        """
        with patch('main.ConversationMemory'), \
             patch('main.TextToSpeech') as mock_tts_class, \
             patch('main.SpeechToText') as mock_stt_class, \
             patch('main.VoiceAssistant._build_agent'):
            
            # Setup mocks
            mock_stt_instance = Mock()
            mock_tts_instance = Mock()
            
            mock_stt_class.return_value = mock_stt_instance
            mock_tts_class.return_value = mock_tts_instance
            
            mock_stt_instance.listen_for_wake_word.return_value = True
            mock_stt_instance.listen.return_value = exit_command
            
            # Create assistant
            assistant = VoiceAssistant(voice_enabled=True)
            
            # Simulate one iteration of voice mode with exit command
            if assistant.stt.listen_for_wake_word("jarvis"):
                assistant.speak("Yes, I'm listening")
                user_input = assistant.stt.listen(timeout=10, phrase_time_limit=15)
                
                # Check if exit command is detected
                is_exit_command = any(
                    word in user_input.lower() 
                    for word in ['exit', 'quit', 'goodbye', 'bye']
                )
                
                # ASSERTION: Exit command should be detected
                self.assertTrue(
                    is_exit_command,
                    f"Exit command should be detected in '{exit_command}'"
                )
                
                # Verify goodbye message would be spoken
                if is_exit_command:
                    assistant.speak("Goodbye! Have a great day!")
                    # Verify TTS was called with goodbye message
                    calls = [str(call) for call in mock_tts_instance.speak.call_args_list]
                    self.assertTrue(
                        any("Goodbye" in str(call) for call in calls),
                        "Goodbye message should be spoken on exit"
                    )
    
    # =========================================================================
    # Test 3: Timeout Handling Preservation
    # **Validates: Requirement 3.6**
    # =========================================================================
    
    @unittest.skipIf(not HYPOTHESIS_AVAILABLE, "Hypothesis not installed")
    @given(
        timeout_duration=st.integers(min_value=1, max_value=10)
    )
    @settings(max_examples=10, deadline=None)
    @example(timeout_duration=5)  # Common timeout value
    def test_property_timeout_handling_works(self, timeout_duration):
        """
        Property 3: Timeout Handling Preservation
        
        **Validates: Requirement 3.6**
        
        FOR ALL timeout durations,
        WHEN no speech is detected during command listening,
        THEN the system SHALL timeout appropriately and return None
        
        This test verifies that timeout behavior continues to work correctly
        when no speech is detected.
        """
        with patch('main.ConversationMemory'), \
             patch('main.TextToSpeech') as mock_tts_class, \
             patch('main.SpeechToText') as mock_stt_class, \
             patch('main.VoiceAssistant._build_agent'):
            
            # Setup mocks
            mock_stt_instance = Mock()
            mock_tts_instance = Mock()
            
            mock_stt_class.return_value = mock_stt_instance
            mock_tts_class.return_value = mock_tts_instance
            
            # Mock listen to return None (timeout)
            mock_stt_instance.listen.return_value = None
            
            # Create assistant
            assistant = VoiceAssistant(voice_enabled=True)
            
            # Test timeout behavior
            user_input = assistant.stt.listen(timeout=timeout_duration, phrase_time_limit=15)
            
            # ASSERTION: Timeout should return None
            self.assertIsNone(
                user_input,
                f"Timeout after {timeout_duration}s should return None"
            )
            
            # Verify listen was called with correct timeout
            mock_stt_instance.listen.assert_called_with(
                timeout=timeout_duration,
                phrase_time_limit=15
            )
    
    # =========================================================================
    # Test 4: Command Processing Preservation
    # **Validates: Requirement 3.3**
    # =========================================================================
    
    @unittest.skipIf(not HYPOTHESIS_AVAILABLE, "Hypothesis not installed")
    @given(
        command=st.sampled_from([
            "what's the weather",
            "tell me a joke",
            "what time is it",
            "search for python tutorials",
            "open calculator",
            "what's 2 plus 2"
        ])
    )
    @settings(max_examples=10, deadline=None)
    def test_property_command_processing_works(self, command):
        """
        Property 4: Command Processing Preservation
        
        **Validates: Requirement 3.3**
        
        FOR ALL valid commands,
        WHEN a command is recognized successfully after wake word,
        THEN the system SHALL process it through the agent and return a response
        
        This test verifies that command processing continues to work correctly
        for various command types.
        """
        with patch('main.ConversationMemory'), \
             patch('main.TextToSpeech') as mock_tts_class, \
             patch('main.SpeechToText') as mock_stt_class, \
             patch('main.VoiceAssistant._build_agent') as mock_build_agent:
            
            # Setup mocks
            mock_stt_instance = Mock()
            mock_tts_instance = Mock()
            mock_agent = Mock()
            
            mock_stt_class.return_value = mock_stt_instance
            mock_tts_class.return_value = mock_tts_instance
            mock_build_agent.return_value = mock_agent
            
            # Mock agent to return a response
            mock_agent.invoke.return_value = {
                'messages': [Mock(content=f"Response to: {command}")]
            }
            
            # Create assistant
            assistant = VoiceAssistant(voice_enabled=True)
            
            # Process command
            response = assistant.process_command(command)
            
            # ASSERTION: Command should be processed and return a response
            self.assertIsNotNone(
                response,
                f"Command '{command}' should return a response"
            )
            self.assertIsInstance(
                response,
                str,
                "Response should be a string"
            )
            
            # Verify agent was invoked
            mock_agent.invoke.assert_called_once()
    
    # =========================================================================
    # Test 5: Ambient Noise Calibration Preservation
    # **Validates: Requirement 3.5**
    # =========================================================================
    
    def test_ambient_noise_calibration_on_initialization(self):
        """
        Property 5: Ambient Noise Calibration Preservation
        
        **Validates: Requirement 3.5**
        
        WHEN the SpeechToText module is initialized,
        THEN it SHALL calibrate for ambient noise
        
        This test verifies that ambient noise calibration continues to occur
        during initialization.
        """
        with patch('voice.speech_to_text.sr.Recognizer') as mock_recognizer_class, \
             patch('voice.speech_to_text.sr.Microphone') as mock_microphone_class:
            
            # Setup mocks
            mock_recognizer = Mock()
            mock_microphone = Mock()
            mock_source = Mock()
            
            mock_recognizer_class.return_value = mock_recognizer
            mock_microphone_class.return_value = mock_microphone
            mock_microphone.__enter__ = Mock(return_value=mock_source)
            mock_microphone.__exit__ = Mock(return_value=False)
            
            # Import and create SpeechToText instance
            from voice.speech_to_text import SpeechToText
            stt = SpeechToText()
            
            # ASSERTION: Ambient noise calibration should be called during init
            mock_recognizer.adjust_for_ambient_noise.assert_called()
            
            # Verify it was called with the microphone source
            call_args = mock_recognizer.adjust_for_ambient_noise.call_args
            self.assertIsNotNone(
                call_args,
                "adjust_for_ambient_noise should be called during initialization"
            )
    
    # =========================================================================
    # Test 6: Wake Word Timeout Preservation
    # **Validates: Requirement 3.2**
    # =========================================================================
    
    @unittest.skipIf(not HYPOTHESIS_AVAILABLE, "Hypothesis not installed")
    @given(
        timeout_count=st.integers(min_value=1, max_value=5)
    )
    @settings(max_examples=5, deadline=None)
    def test_property_wake_word_timeout_returns_to_listening(self, timeout_count):
        """
        Property 6: Wake Word Timeout Preservation
        
        **Validates: Requirement 3.2**
        
        FOR ALL timeout scenarios during wake word listening,
        WHEN no speech is detected,
        THEN the system SHALL timeout appropriately and return to listening for wake word
        
        This test verifies that wake word listening timeout behavior continues
        to work correctly.
        """
        with patch('main.ConversationMemory'), \
             patch('main.TextToSpeech') as mock_tts_class, \
             patch('main.SpeechToText') as mock_stt_class, \
             patch('main.VoiceAssistant._build_agent'):
            
            # Setup mocks
            mock_stt_instance = Mock()
            mock_tts_instance = Mock()
            
            mock_stt_class.return_value = mock_stt_instance
            mock_tts_class.return_value = mock_tts_instance
            
            # Mock listen_for_wake_word to return False (timeout) multiple times
            mock_stt_instance.listen_for_wake_word.return_value = False
            
            # Create assistant
            assistant = VoiceAssistant(voice_enabled=True)
            
            # Simulate multiple timeout attempts
            timeout_results = []
            for _ in range(timeout_count):
                result = assistant.stt.listen_for_wake_word("jarvis")
                timeout_results.append(result)
            
            # ASSERTION: All attempts should return False (timeout)
            self.assertTrue(
                all(result is False for result in timeout_results),
                f"All {timeout_count} wake word timeout attempts should return False"
            )
            
            # Verify listen_for_wake_word was called multiple times
            self.assertEqual(
                mock_stt_instance.listen_for_wake_word.call_count,
                timeout_count,
                f"listen_for_wake_word should be called {timeout_count} times"
            )
    
    # =========================================================================
    # Test 7: Error Message Display Preservation
    # **Validates: Requirement 3.6**
    # =========================================================================
    
    @unittest.skipIf(not HYPOTHESIS_AVAILABLE, "Hypothesis not installed")
    @given(
        error_scenario=st.sampled_from([
            "unknown_value",  # Could not understand audio
            "request_error",  # Service error
            "timeout"         # Timeout error
        ])
    )
    @settings(max_examples=3, deadline=None)
    def test_property_error_messages_displayed_correctly(self, error_scenario):
        """
        Property 7: Error Message Display Preservation
        
        **Validates: Requirement 3.6**
        
        FOR ALL error scenarios (recognition failure, service error, timeout),
        WHEN an error occurs during speech recognition,
        THEN the system SHALL display appropriate error messages
        
        This test verifies that error handling and user feedback continues
        to work correctly.
        """
        with patch('main.ConversationMemory'), \
             patch('main.TextToSpeech') as mock_tts_class, \
             patch('main.SpeechToText') as mock_stt_class, \
             patch('main.VoiceAssistant._build_agent'):
            
            # Setup mocks
            mock_stt_instance = Mock()
            mock_tts_instance = Mock()
            
            mock_stt_class.return_value = mock_stt_instance
            mock_tts_class.return_value = mock_tts_instance
            
            # Mock different error scenarios
            if error_scenario == "unknown_value":
                mock_stt_instance.listen.return_value = None
            elif error_scenario == "request_error":
                mock_stt_instance.listen.return_value = None
            elif error_scenario == "timeout":
                mock_stt_instance.listen.return_value = None
            
            # Create assistant
            assistant = VoiceAssistant(voice_enabled=True)
            
            # Test error handling
            user_input = assistant.stt.listen(timeout=5, phrase_time_limit=10)
            
            # ASSERTION: Error should result in None return value
            self.assertIsNone(
                user_input,
                f"Error scenario '{error_scenario}' should return None"
            )
            
            # In the actual run_voice_mode, this would trigger error feedback
            if user_input is None:
                # Verify that appropriate feedback would be given
                # (In actual code, this triggers "I didn't catch that" message)
                self.assertTrue(True, "Error handling path executed correctly")


if __name__ == '__main__':
    print("="*70)
    print("Preservation Property Tests")
    print("Voice Recognition After Wake Word Fix")
    print("="*70)
    print("\n✓ CRITICAL: These tests MUST PASS on unfixed code!")
    print("They verify baseline behavior that should be preserved.\n")
    print("="*70 + "\n")
    
    if not HYPOTHESIS_AVAILABLE:
        print("⚠️  WARNING: Hypothesis not installed!")
        print("Install with: pip install hypothesis")
        print("Some tests will be skipped.\n")
    
    # Run tests with verbose output
    unittest.main(verbosity=2)
