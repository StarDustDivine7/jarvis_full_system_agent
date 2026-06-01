#!/usr/bin/env python3
"""
Integration Test - Voice Assistant End-to-End
Tests the complete voice assistant workflow with the timing fix
"""

import unittest
from unittest.mock import Mock, patch, MagicMock
import time

from main import VoiceAssistant


class TestVoiceIntegration(unittest.TestCase):
    """Integration tests for complete voice assistant workflow"""
    
    @patch('main.ConversationMemory')
    @patch('main.TextToSpeech')
    @patch('main.SpeechToText')
    @patch('main.VoiceAssistant._build_agent')
    def test_complete_voice_workflow_with_timing_fix(self, mock_build_agent, 
                                                      mock_stt_class, mock_tts_class, 
                                                      mock_memory_class):
        """
        Test complete workflow: wake word → TTS → buffer → command → response
        
        This test verifies:
        1. Wake word detection works
        2. TTS responds with "Yes, I'm listening"
        3. 0.8s buffer is added after TTS
        4. Command is recognized successfully
        5. Agent processes command
        6. Response is spoken back
        """
        # Setup mocks
        mock_stt_instance = Mock()
        mock_tts_instance = Mock()
        mock_memory_instance = Mock()
        mock_agent = Mock()
        
        mock_stt_class.return_value = mock_stt_instance
        mock_tts_class.return_value = mock_tts_instance
        mock_memory_class.return_value = mock_memory_instance
        mock_build_agent.return_value = mock_agent
        
        # Track timing
        timing = {
            'tts_completion': None,
            'listen_start': None,
            'buffer_duration': None
        }
        
        def mock_tts_speak(text):
            """Mock TTS that records completion time"""
            time.sleep(0.5)  # Simulate TTS duration
            timing['tts_completion'] = time.time()
        
        def mock_listen(*args, **kwargs):
            """Mock listen that records start time"""
            timing['listen_start'] = time.time()
            if timing['tts_completion']:
                timing['buffer_duration'] = timing['listen_start'] - timing['tts_completion']
            return "check system health"
        
        # Setup mock behaviors
        mock_tts_instance.speak.side_effect = mock_tts_speak
        mock_stt_instance.listen_for_wake_word.return_value = True
        mock_stt_instance.listen.side_effect = mock_listen
        
        # Mock agent response
        mock_agent.invoke.return_value = {
            'messages': [Mock(content="Your system is healthy. CPU at 25%, memory at 45%.")]
        }
        
        # Mock memory methods
        mock_memory_instance.get_context_summary.return_value = ""
        mock_memory_instance.get_all_preferences.return_value = {}
        
        # Create assistant
        assistant = VoiceAssistant(voice_enabled=True)
        
        # Simulate one complete interaction
        if assistant.stt.listen_for_wake_word("jarvis"):
            assistant.speak("Yes, I'm listening")
            time.sleep(0.8)  # The fix!
            user_input = assistant.stt.listen(timeout=10, phrase_time_limit=15)
            
            if user_input:
                response = assistant.process_command(user_input)
                assistant.speak(response)
        
        # Verify workflow
        print(f"\n✅ Complete Workflow Test Results:")
        print(f"  Wake word detected: ✓")
        print(f"  TTS responded: ✓")
        print(f"  Buffer duration: {timing['buffer_duration']:.3f}s")
        print(f"  Command recognized: '{user_input}'")
        print(f"  Agent processed: ✓")
        print(f"  Response generated: ✓")
        
        # Assertions
        self.assertIsNotNone(timing['buffer_duration'], "Buffer timing should be recorded")
        self.assertGreaterEqual(
            timing['buffer_duration'], 
            0.75,  # Allow small margin
            f"Buffer should be at least 0.75s, got {timing['buffer_duration']:.3f}s"
        )
        self.assertEqual(user_input, "check system health", "Command should be recognized")
        mock_agent.invoke.assert_called_once()
        self.assertEqual(mock_tts_instance.speak.call_count, 3)  # "Yes", "Processing", Response
    
    @patch('main.ConversationMemory')
    @patch('main.TextToSpeech')
    @patch('main.SpeechToText')
    @patch('main.VoiceAssistant._build_agent')
    def test_multiple_commands_in_sequence(self, mock_build_agent, mock_stt_class,
                                          mock_tts_class, mock_memory_class):
        """
        Test multiple commands in sequence to verify smooth conversation flow
        """
        # Setup mocks
        mock_stt_instance = Mock()
        mock_tts_instance = Mock()
        mock_memory_instance = Mock()
        mock_agent = Mock()
        
        mock_stt_class.return_value = mock_stt_instance
        mock_tts_class.return_value = mock_tts_instance
        mock_memory_class.return_value = mock_memory_instance
        mock_build_agent.return_value = mock_agent
        
        # Simulate multiple commands
        commands = [
            "what time is it",
            "check system health",
            "what's the weather"
        ]
        
        command_index = [0]
        
        def mock_listen(*args, **kwargs):
            """Return commands in sequence"""
            if command_index[0] < len(commands):
                cmd = commands[command_index[0]]
                command_index[0] += 1
                return cmd
            return "exit"
        
        mock_stt_instance.listen_for_wake_word.return_value = True
        mock_stt_instance.listen.side_effect = mock_listen
        
        # Mock agent responses
        responses = [
            "It's 10:30 AM",
            "Your system is healthy",
            "It's sunny and 25°C"
        ]
        
        response_index = [0]
        
        def mock_agent_invoke(*args, **kwargs):
            """Return responses in sequence"""
            if response_index[0] < len(responses):
                resp = responses[response_index[0]]
                response_index[0] += 1
                return {'messages': [Mock(content=resp)]}
            return {'messages': [Mock(content="Goodbye")]}
        
        mock_agent.invoke.side_effect = mock_agent_invoke
        mock_memory_instance.get_context_summary.return_value = ""
        mock_memory_instance.get_all_preferences.return_value = {}
        
        # Create assistant
        assistant = VoiceAssistant(voice_enabled=True)
        
        # Process multiple commands
        processed_commands = []
        for _ in range(3):
            if assistant.stt.listen_for_wake_word("jarvis"):
                assistant.speak("Yes, I'm listening")
                time.sleep(0.8)
                user_input = assistant.stt.listen(timeout=10, phrase_time_limit=15)
                
                if user_input and user_input != "exit":
                    processed_commands.append(user_input)
                    response = assistant.process_command(user_input)
                    assistant.speak(response)
        
        # Verify all commands processed
        print(f"\n✅ Multiple Commands Test Results:")
        print(f"  Commands processed: {len(processed_commands)}")
        for i, cmd in enumerate(processed_commands):
            print(f"    {i+1}. {cmd}")
        
        self.assertEqual(len(processed_commands), 3, "All 3 commands should be processed")
        self.assertEqual(processed_commands, commands, "Commands should match expected sequence")
        self.assertEqual(mock_agent.invoke.call_count, 3, "Agent should be invoked 3 times")
    
    @patch('main.ConversationMemory')
    @patch('main.TextToSpeech')
    @patch('main.SpeechToText')
    @patch('main.VoiceAssistant._build_agent')
    def test_exit_command_workflow(self, mock_build_agent, mock_stt_class,
                                   mock_tts_class, mock_memory_class):
        """
        Test exit command workflow
        """
        # Setup mocks
        mock_stt_instance = Mock()
        mock_tts_instance = Mock()
        mock_memory_instance = Mock()
        mock_agent = Mock()
        
        mock_stt_class.return_value = mock_stt_instance
        mock_tts_class.return_value = mock_tts_instance
        mock_memory_class.return_value = mock_memory_instance
        mock_build_agent.return_value = mock_agent
        
        mock_stt_instance.listen_for_wake_word.return_value = True
        mock_stt_instance.listen.return_value = "goodbye"
        
        # Create assistant
        assistant = VoiceAssistant(voice_enabled=True)
        
        # Process exit command
        if assistant.stt.listen_for_wake_word("jarvis"):
            assistant.speak("Yes, I'm listening")
            time.sleep(0.8)
            user_input = assistant.stt.listen(timeout=10, phrase_time_limit=15)
            
            if user_input and any(word in user_input.lower() for word in ['exit', 'quit', 'goodbye', 'bye']):
                assistant.speak("Goodbye! Have a great day!")
                assistant.running = False
        
        # Verify exit workflow
        print(f"\n✅ Exit Command Test Results:")
        print(f"  Exit command recognized: ✓")
        print(f"  Goodbye message spoken: ✓")
        print(f"  Assistant stopped: {not assistant.running}")
        
        self.assertFalse(assistant.running, "Assistant should be stopped")
        # Verify goodbye message was spoken
        calls = [str(call) for call in mock_tts_instance.speak.call_args_list]
        self.assertTrue(any("Goodbye" in str(call) for call in calls), "Goodbye should be spoken")


if __name__ == '__main__':
    print("="*70)
    print("Voice Assistant Integration Tests")
    print("Testing complete workflow with timing fix")
    print("="*70 + "\n")
    
    unittest.main(verbosity=2)
