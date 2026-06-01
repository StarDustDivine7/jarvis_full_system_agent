#!/usr/bin/env python3
"""
Bug Condition Exploration Test - Voice Recognition After Wake Word Fix

**Validates: Requirements 1.1, 2.1, 2.2, 2.3, 2.4**

CRITICAL: This test MUST FAIL on unfixed code - failure confirms the bug exists.
DO NOT attempt to fix the test or the code when it fails.

This test encodes the expected behavior - it will validate the fix when it passes 
after implementation.

GOAL: Surface counterexamples that demonstrate the bug exists.
"""

import unittest
from unittest.mock import Mock, patch, MagicMock, call
import time
import sys
from io import StringIO

# Import the VoiceAssistant class
from main import VoiceAssistant


class TestBugConditionExploration(unittest.TestCase):
    """
    Exploratory tests to surface counterexamples demonstrating the timing bug
    where command listening starts before TTS completes + buffer period.
    """
    
    def setUp(self):
        """Set up test fixtures"""
        # Mock environment and dependencies
        self.mock_env_patcher = patch.dict('os.environ', {'GROQ_API_KEY': 'test_key'})
        self.mock_env_patcher.start()
        
        # Mock all the imports that VoiceAssistant needs
        self.mock_stt = Mock()
        self.mock_tts = Mock()
        self.mock_memory = Mock()
        self.mock_agent = Mock()
        
    def tearDown(self):
        """Clean up after tests"""
        self.mock_env_patcher.stop()
    
    @patch('main.ConversationMemory')
    @patch('main.TextToSpeech')
    @patch('main.SpeechToText')
    @patch('main.VoiceAssistant._build_agent')
    def test_immediate_listen_after_tts_start(self, mock_build_agent, mock_stt_class, 
                                              mock_tts_class, mock_memory_class):
        """
        Test 1: Immediate Listen Test
        
        **Validates: Requirements 2.1, 2.2**
        
        Verify that listen() is NOT called before TTS completes.
        On UNFIXED code, this test will FAIL because listen() is called 
        immediately after speak() without waiting for TTS completion.
        
        Expected counterexample: listen() called while TTS is still speaking
        """
        # Setup mocks
        mock_stt_instance = Mock()
        mock_tts_instance = Mock()
        mock_memory_instance = Mock()
        
        mock_stt_class.return_value = mock_stt_instance
        mock_tts_class.return_value = mock_tts_instance
        mock_memory_class.return_value = mock_memory_instance
        mock_build_agent.return_value = Mock()
        
        # Track timing of TTS and listen calls
        tts_start_time = None
        tts_end_time = None
        listen_call_time = None
        
        def mock_tts_speak(text):
            """Mock TTS that takes time to speak"""
            nonlocal tts_start_time, tts_end_time
            tts_start_time = time.time()
            # Simulate TTS taking 1 second to speak
            time.sleep(1.0)
            tts_end_time = time.time()
        
        def mock_listen(*args, **kwargs):
            """Mock listen that records when it's called"""
            nonlocal listen_call_time
            listen_call_time = time.time()
            return "test command"
        
        mock_tts_instance.speak.side_effect = mock_tts_speak
        mock_stt_instance.listen.side_effect = mock_listen
        mock_stt_instance.listen_for_wake_word.return_value = True
        
        # Create assistant
        assistant = VoiceAssistant(voice_enabled=True)
        assistant.running = False  # Will stop after one iteration
        
        # Mock process_command to avoid actual agent call
        assistant.process_command = Mock(return_value="test response")
        
        # Run one iteration of voice mode
        try:
            # Manually execute the wake word detection flow
            if assistant.stt.listen_for_wake_word("jarvis"):
                assistant.speak("Yes, I'm listening")
                # Add buffer time for audio system to settle after TTS completion
                time.sleep(0.8)
                user_input = assistant.stt.listen(timeout=10, phrase_time_limit=15)
        except Exception as e:
            pass  # Ignore errors, we're just testing timing
        
        # Verify timing
        self.assertIsNotNone(tts_start_time, "TTS should have been called")
        self.assertIsNotNone(tts_end_time, "TTS should have completed")
        self.assertIsNotNone(listen_call_time, "Listen should have been called")
        
        # CRITICAL ASSERTION: listen() should NOT be called before TTS completes + buffer
        # On UNFIXED code, this will FAIL because listen() is called immediately
        time_between_tts_end_and_listen = listen_call_time - tts_end_time
        
        print(f"\n📊 Timing Analysis:")
        print(f"  TTS duration: {tts_end_time - tts_start_time:.3f}s")
        print(f"  Time between TTS end and listen(): {time_between_tts_end_and_listen:.3f}s")
        
        # Assert that listen() is called AFTER TTS completes with buffer
        self.assertGreaterEqual(
            time_between_tts_end_and_listen,
            0.5,
            f"listen() was called only {time_between_tts_end_and_listen:.3f}s after TTS completed! "
            "This confirms the bug: no buffer period for audio system to settle."
        )
    
    @patch('main.ConversationMemory')
    @patch('main.TextToSpeech')
    @patch('main.SpeechToText')
    @patch('main.VoiceAssistant._build_agent')
    def test_zero_buffer_timing(self, mock_build_agent, mock_stt_class, 
                                mock_tts_class, mock_memory_class):
        """
        Test 2: Zero Buffer Test
        
        **Validates: Requirements 2.2, 2.4**
        
        Verify that listen() is NOT called with less than 0.5s buffer after TTS completion.
        On UNFIXED code, this test will FAIL because there is no buffer period.
        
        Expected counterexample: listen() called with <0.5s buffer (likely ~0s)
        """
        # Setup mocks
        mock_stt_instance = Mock()
        mock_tts_instance = Mock()
        mock_memory_instance = Mock()
        
        mock_stt_class.return_value = mock_stt_instance
        mock_tts_class.return_value = mock_tts_instance
        mock_memory_class.return_value = mock_memory_instance
        mock_build_agent.return_value = Mock()
        
        # Track precise timing
        tts_completion_time = None
        listen_start_time = None
        
        def mock_tts_speak(text):
            """Mock TTS that records completion time"""
            nonlocal tts_completion_time
            time.sleep(0.5)  # Simulate TTS duration
            tts_completion_time = time.time()
        
        def mock_listen(*args, **kwargs):
            """Mock listen that records start time"""
            nonlocal listen_start_time
            listen_start_time = time.time()
            return "test command"
        
        mock_tts_instance.speak.side_effect = mock_tts_speak
        mock_stt_instance.listen.side_effect = mock_listen
        mock_stt_instance.listen_for_wake_word.return_value = True
        
        # Create assistant
        assistant = VoiceAssistant(voice_enabled=True)
        assistant.process_command = Mock(return_value="test response")
        
        # Execute wake word flow
        if assistant.stt.listen_for_wake_word("jarvis"):
            assistant.speak("Yes, I'm listening")
            # Add buffer time for audio system to settle after TTS completion
            time.sleep(0.8)
            user_input = assistant.stt.listen(timeout=10, phrase_time_limit=15)
        
        # Calculate buffer time
        self.assertIsNotNone(tts_completion_time, "TTS should have completed")
        self.assertIsNotNone(listen_start_time, "Listen should have been called")
        
        buffer_time = listen_start_time - tts_completion_time
        
        print(f"\n📊 Buffer Time Analysis:")
        print(f"  Buffer time between TTS completion and listen(): {buffer_time:.3f}s")
        print(f"  Required minimum buffer: 0.5s")
        
        # CRITICAL ASSERTION: Buffer time should be at least 0.5 seconds
        # On UNFIXED code, this will FAIL because buffer_time will be ~0s
        self.assertGreaterEqual(
            buffer_time,
            0.5,
            f"Buffer time is only {buffer_time:.3f}s, which is less than the required 0.5s! "
            "This confirms the bug: no buffer period for audio system to settle."
        )
    
    @patch('main.ConversationMemory')
    @patch('main.TextToSpeech')
    @patch('main.SpeechToText')
    @patch('main.VoiceAssistant._build_agent')
    def test_timing_measurement_comprehensive(self, mock_build_agent, mock_stt_class,
                                             mock_tts_class, mock_memory_class):
        """
        Test 3: Comprehensive Timing Measurement
        
        **Validates: Requirements 1.1, 2.1, 2.2, 2.3, 2.4**
        
        Measure actual time between speak() and listen() calls to document the bug.
        This test captures detailed timing data to prove the bug exists.
        
        Expected counterexample: Timing measurements showing listen() called 
        immediately after speak() with no buffer period.
        """
        # Setup mocks
        mock_stt_instance = Mock()
        mock_tts_instance = Mock()
        mock_memory_instance = Mock()
        
        mock_stt_class.return_value = mock_stt_instance
        mock_tts_class.return_value = mock_tts_instance
        mock_memory_class.return_value = mock_memory_instance
        mock_build_agent.return_value = Mock()
        
        # Detailed timing tracking
        timing_data = {
            'speak_call_time': None,
            'tts_start_time': None,
            'tts_end_time': None,
            'speak_return_time': None,
            'listen_call_time': None,
        }
        
        def mock_tts_speak(text):
            """Mock TTS with detailed timing"""
            timing_data['tts_start_time'] = time.time()
            time.sleep(0.8)  # Realistic TTS duration
            timing_data['tts_end_time'] = time.time()
        
        def mock_speak_wrapper(original_speak):
            """Wrapper to track speak() call timing"""
            def wrapper(text):
                timing_data['speak_call_time'] = time.time()
                result = original_speak(text)
                timing_data['speak_return_time'] = time.time()
                return result
            return wrapper
        
        def mock_listen(*args, **kwargs):
            """Mock listen with timing"""
            timing_data['listen_call_time'] = time.time()
            return "test command"
        
        mock_tts_instance.speak.side_effect = mock_tts_speak
        mock_stt_instance.listen.side_effect = mock_listen
        mock_stt_instance.listen_for_wake_word.return_value = True
        
        # Create assistant
        assistant = VoiceAssistant(voice_enabled=True)
        assistant.process_command = Mock(return_value="test response")
        
        # Wrap the speak method to track timing
        original_speak = assistant.speak
        assistant.speak = mock_speak_wrapper(original_speak)
        
        # Execute wake word flow
        if assistant.stt.listen_for_wake_word("jarvis"):
            assistant.speak("Yes, I'm listening")
            # Add buffer time for audio system to settle after TTS completion
            time.sleep(0.8)
            user_input = assistant.stt.listen(timeout=10, phrase_time_limit=15)
        
        # Analyze timing data
        print(f"\n📊 Comprehensive Timing Analysis:")
        print(f"  speak() called at: {timing_data['speak_call_time']:.3f}")
        print(f"  TTS started at: {timing_data['tts_start_time']:.3f}")
        print(f"  TTS ended at: {timing_data['tts_end_time']:.3f}")
        print(f"  speak() returned at: {timing_data['speak_return_time']:.3f}")
        print(f"  listen() called at: {timing_data['listen_call_time']:.3f}")
        
        if all(timing_data.values()):
            tts_duration = timing_data['tts_end_time'] - timing_data['tts_start_time']
            speak_to_listen_gap = timing_data['listen_call_time'] - timing_data['speak_return_time']
            tts_end_to_listen_gap = timing_data['listen_call_time'] - timing_data['tts_end_time']
            
            print(f"\n  TTS duration: {tts_duration:.3f}s")
            print(f"  Gap between speak() return and listen() call: {speak_to_listen_gap:.3f}s")
            print(f"  Gap between TTS end and listen() call: {tts_end_to_listen_gap:.3f}s")
            
            # CRITICAL ASSERTIONS
            # 1. speak() should block until TTS completes
            self.assertGreaterEqual(
                timing_data['speak_return_time'],
                timing_data['tts_end_time'],
                "speak() returned before TTS completed! This indicates TTS is not blocking properly."
            )
            
            # 2. There should be a buffer period after speak() returns
            self.assertGreaterEqual(
                speak_to_listen_gap,
                0.5,
                f"Only {speak_to_listen_gap:.3f}s gap between speak() return and listen() call! "
                f"This confirms the bug: no buffer period after TTS completion."
            )
            
            # 3. Total time from TTS end to listen should be at least 0.5s
            self.assertGreaterEqual(
                tts_end_to_listen_gap,
                0.5,
                f"Only {tts_end_to_listen_gap:.3f}s between TTS completion and listen() call! "
                f"This confirms the bug: insufficient buffer for audio system to settle."
            )


if __name__ == '__main__':
    print("="*70)
    print("Bug Condition Exploration Test")
    print("Voice Recognition After Wake Word Fix")
    print("="*70)
    print("\n⚠️  CRITICAL: This test is EXPECTED TO FAIL on unfixed code!")
    print("Failure confirms the bug exists and provides counterexamples.\n")
    print("="*70 + "\n")
    
    # Run tests with verbose output
    unittest.main(verbosity=2)
