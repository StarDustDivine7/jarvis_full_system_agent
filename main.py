#!/usr/bin/env python3
"""
Jarvis - AI Voice Assistant
Complete voice-activated AI assistant with continuous listening and self-improvement
"""

import os
import sys
import time
import logging
from dotenv import load_dotenv
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('jarvis.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load environment variables
load_dotenv()

# Import modules
try:
    from voice.continuous_listener import ContinuousListener
    from voice.text_to_speech import TextToSpeech
    from voice.reliable_tts import ReliableTTS
    from memory.conversation_memory import ConversationMemory
    from memory.self_improvement import SelfImprovement
    
    # Import AI agent
    from langchain_ollama import ChatOllama
    from langgraph.prebuilt import create_react_agent
    from langgraph.checkpoint.memory import MemorySaver
    from langchain_core.messages import HumanMessage, SystemMessage
    
    # Import all tools
    from tools.get_time import get_time
    from tools.get_location import get_location
    from tools.open_browser import open_browser
    from tools.open_youtube import youtube
    from tools.google_search import google_search
    from tools.ddg_research import ddg_research
    from tools.gui import gui
    from tools.send_whats_app import send_whatsapp
    from tools.shell import shell
    from tools.read_file import read_file
    from tools.write_file import write_file
    from tools.patch_file import patch_file
    
    # System monitoring
    from tools.system.process_manager import list_processes, get_process_info, kill_process
    from tools.system.system_monitor import (
        get_system_info, get_cpu_usage, get_memory_usage,
        get_disk_usage, get_network_stats, get_system_health
    )
    
    # Git operations
    from tools.dev.git_operations import (
        git_status, git_clone, git_pull, git_add,
        git_commit, git_push, git_branch_list,
        git_checkout, git_log, git_diff
    )
    
    # Mouse control
    from tools.mouse_control import (
        move_mouse, click_mouse, double_click,
        scroll_mouse, get_mouse_position, drag_mouse
    )
    
    # Browser control
    from tools.browser_control import (
        click_on_screen, scroll_page, press_key, type_text,
        browser_back, browser_forward, refresh_page,
        new_tab, close_tab, get_screen_size,
        youtube_play_first_video, youtube_play_pause,
        youtube_next_video, youtube_previous_video,
        youtube_fullscreen, youtube_volume_up, youtube_volume_down
    )
    
except ImportError as e:
    logger.error(f"Failed to import required modules: {e}")
    print(f"\n❌ Missing dependencies. Please run: pip install -r requirements.txt\n")
    sys.exit(1)


# System prompt for the AI
SYSTEM_PROMPT = """You are Jarvis, an intelligent voice-activated AI assistant with full computer control.

PERSONALITY:
- Professional, friendly, and efficient
- Proactive and helpful
- Conversational and natural
- Remember user preferences and context

CAPABILITIES:
- System monitoring and control
- Process management
- File operations
- Git operations
- Web search and research
- Shell command execution
- Mouse and cursor control
- **Advanced browser interaction** - click, scroll, navigate, control videos
- Task automation
- Self-improvement through learning

BROWSER INTERACTION SKILLS:
When user asks to play music/videos on YouTube:
1. Use 'youtube' tool to search and open YouTube
2. Wait 2-3 seconds for page to load
3. Use 'youtube_play_first_video' to click the first video
4. Use 'youtube_play_pause' to control playback
5. If user doesn't like it, use 'browser_back' to go back
6. Use 'scroll_page' to see more videos
7. Click on different videos using 'click_on_screen' with coordinates

YOUTUBE CONTROLS:
- youtube_play_pause: Play/pause video
- youtube_next_video: Skip to next video
- youtube_previous_video: Go to previous video
- youtube_volume_up/down: Adjust volume
- youtube_fullscreen: Toggle fullscreen
- browser_back: Go back if user doesn't like current video
- scroll_page: Scroll to see more videos

WORKFLOW FOR "PLAY BOLLYWOOD MUSIC":
1. youtube("bollywood music")
2. Wait 2 seconds (tell user "Opening YouTube and searching...")
3. youtube_play_first_video() - clicks first video
4. Tell user "Playing first video"
5. If user says "I don't like this":
   - browser_back() - go back to search results
   - scroll_page("down", 2) - scroll to see more videos
   - youtube_play_first_video() - try another video
6. Repeat until user is happy

MOUSE CONTROL:
- Get screen size first: get_screen_size()
- Calculate positions (e.g., center = width/2, height/2)
- Use click_on_screen(x, y) to click specific locations
- Use scroll_page() to scroll web pages

RESPONSE STYLE:
- Keep responses brief and clear for voice output
- Be conversational and natural
- Confirm actions: "Opening YouTube...", "Playing first video...", "Going back..."
- Ask for feedback: "Do you like this song?"
- Learn from mistakes and improve over time

IMPORTANT:
- You have access to conversation history and user preferences
- Use context to provide personalized assistance
- Learn from each interaction to improve future responses
- If unsure, ask for clarification rather than guessing
- Always confirm before dangerous operations
- When controlling browser, describe what you're doing
"""


class JarvisAssistant:
    """Main Jarvis Assistant Class"""
    
    def __init__(
        self,
        voice_enabled: bool = True,
        wake_word: str = "jarvis",
        listen_duration: int = 300  # 5 minutes
    ):
        """
        Initialize Jarvis assistant.
        
        Args:
            voice_enabled: Enable voice input/output
            wake_word: Wake word to activate assistant
            listen_duration: Seconds to stay active after wake word (default 5 min)
        """
        self.voice_enabled = voice_enabled
        self.wake_word = wake_word.lower()
        self.listen_duration = listen_duration
        
        # Initialize components
        logger.info("Initializing Jarvis AI Assistant...")
        
        # Voice components
        if self.voice_enabled:
            try:
                self.listener = ContinuousListener(listen_duration=listen_duration)
                self.tts = TextToSpeech()
                self.reliable_tts = ReliableTTS(
                    self.tts,
                    max_retries=int(os.getenv("TTS_MAX_RETRIES", "3"))
                )
                logger.info("✓ Voice components initialized")
            except Exception as e:
                logger.warning(f"Voice components failed: {e}")
                logger.warning("Falling back to text-only mode")
                self.voice_enabled = False
                self.reliable_tts = None
        
        # Memory and learning
        self.memory = ConversationMemory()
        self.learning = SelfImprovement()
        logger.info("✓ Memory and learning systems initialized")
        
        # AI Agent with Ollama
        self.agent = self._build_agent()
        logger.info("✓ AI agent initialized")
        
        # Session state
        self.running = True
        self.conversation_count = 0
        self.in_continuous_mode = False
    
    def _build_agent(self):
        """Build the AI agent with Ollama"""
        # Initialize Ollama
        ollama_model = os.getenv("OLLAMA_MODEL", "llama3.2")
        ollama_base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        
        logger.info(f"Initializing Ollama model: {ollama_model}")
        
        try:
            llm = ChatOllama(
                model=ollama_model,
                base_url=ollama_base_url,
                temperature=0.3
            )
            
            # Test Ollama connection
            test_response = llm.invoke([HumanMessage(content="test")])
            logger.info("✓ Ollama model validated")
            
        except Exception as e:
            logger.error(f"Failed to initialize Ollama: {e}")
            logger.error("Make sure Ollama is running: ollama serve")
            logger.error(f"And model is installed: ollama pull {ollama_model}")
            raise
        
        # All tools
        tools = [
            # Basic tools
            get_time, get_location, open_browser, youtube,
            google_search, ddg_research, gui, send_whatsapp,
            shell, read_file, write_file, patch_file,
            
            # System monitoring
            get_system_info, get_cpu_usage, get_memory_usage,
            get_disk_usage, get_network_stats, get_system_health,
            
            # Process management
            list_processes, get_process_info, kill_process,
            
            # Git operations
            git_status, git_clone, git_pull, git_add,
            git_commit, git_push, git_branch_list,
            git_checkout, git_log, git_diff,
            
            # Mouse control
            move_mouse, click_mouse, double_click,
            scroll_mouse, get_mouse_position, drag_mouse,
            
            # Browser control
            click_on_screen, scroll_page, press_key, type_text,
            browser_back, browser_forward, refresh_page,
            new_tab, close_tab, get_screen_size,
            youtube_play_first_video, youtube_play_pause,
            youtube_next_video, youtube_previous_video,
            youtube_fullscreen, youtube_volume_up, youtube_volume_down,
        ]
        
        # Create agent
        memory_saver = MemorySaver()
        agent = create_react_agent(
            model=llm,
            tools=tools,
            checkpointer=memory_saver
        )
        
        return agent
    
    def speak(self, text: str):
        """Speak text (voice or print) with retry logic"""
        if self.voice_enabled and hasattr(self, 'reliable_tts') and self.reliable_tts:
            print(f"\n🔊 {text}\n")
            success = self.reliable_tts.speak_with_retry(text)
            if not success:
                logger.warning("TTS failed after retries, displaying text only")
                print(f"🤖 Jarvis: {text}\n")
        else:
            print(f"\n🤖 Jarvis: {text}\n")
    
    def process_command(self, user_input: str) -> str:
        """
        Process user command with AI agent.
        
        Args:
            user_input: User's input text
            
        Returns:
            Assistant's response
        """
        start_time = time.time()
        command_id = None
        
        try:
            # Get recent context
            context = self.memory.get_context_summary(limit=3)
            
            # Get user preferences
            preferences = self.memory.get_all_preferences()
            pref_text = ""
            if preferences:
                pref_text = "\n\nUser Preferences:\n"
                for key, value in preferences.items():
                    pref_text += f"- {key}: {value}\n"
            
            # Build full prompt with context
            full_prompt = f"{context}{pref_text}\n\nCurrent request: {user_input}"
            
            # Invoke agent
            response = self.agent.invoke(
                {"messages": [
                    SystemMessage(content=SYSTEM_PROMPT),
                    HumanMessage(content=full_prompt)
                ]},
                config={"configurable": {"thread_id": "main_session"}}
            )
            
            # Extract response
            assistant_reply = response["messages"][-1].content
            
            # Handle empty responses
            if not assistant_reply or not assistant_reply.strip():
                logger.warning("Agent returned empty response")
                last_message = response["messages"][-1]
                if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
                    assistant_reply = "I've executed your request."
                else:
                    assistant_reply = "I processed your request."
            
            # Save to memory
            self.memory.save_conversation(user_input, assistant_reply)
            self.conversation_count += 1
            
            # Log for learning
            execution_time = time.time() - start_time
            command_id = self.learning.log_command(
                command_text=user_input,
                tool_used=None,  # Could extract from response
                success=True,
                execution_time=execution_time
            )
            
            return assistant_reply
            
        except Exception as e:
            error_msg = f"I encountered an error: {str(e)}"
            logger.error(f"Error processing command: {e}", exc_info=True)
            
            # Log failure
            if command_id is None:
                execution_time = time.time() - start_time
                self.learning.log_command(
                    command_text=user_input,
                    success=False,
                    execution_time=execution_time
                )
            
            self.memory.save_conversation(user_input, error_msg)
            return error_msg
    
    def run_voice_mode(self):
        """Run in voice-activated continuous listening mode"""
        self.speak(f"Jarvis online. Say '{self.wake_word}' to activate me.")
        
        print("\n💡 Continuous Listening Mode:")
        print(f"  - Say '{self.wake_word}' to activate")
        print(f"  - I'll listen for {self.listen_duration // 60} minutes after activation")
        print("  - Say 'goodbye' or 'stop listening' to end session early")
        print("  - Press Ctrl+C to exit\n")
        
        while self.running:
            try:
                # Listen for wake word
                print(f"\n🎤 Listening for '{self.wake_word}'...")
                if self.listener.listen_for_wake_word(self.wake_word):
                    self.speak("Yes, I'm listening")
                    time.sleep(0.8)  # Buffer for audio system
                    
                    # Enter continuous listening mode
                    self.in_continuous_mode = True
                    self.listener.listen_continuous(
                        command_callback=self._handle_command,
                        status_callback=self.speak
                    )
                    self.in_continuous_mode = False
                    
                    # Session ended
                    print(f"\n✓ Listening session ended")
                
            except KeyboardInterrupt:
                self.speak("Shutting down...")
                self.running = False
                break
            except Exception as e:
                logger.error(f"Error in voice mode: {e}")
                print(f"❌ Error: {e}")
                self.speak("I encountered an error. Please try again.")
    
    def _handle_command(self, command: str):
        """
        Handle a command in continuous listening mode.
        
        Args:
            command: User command text
        """
        print(f"\n👤 You: {command}")
        self.speak("Processing...")
        
        response = self.process_command(command)
        if response:
            self.speak(response)
        else:
            logger.warning("Empty response from process_command")
            self.speak("I processed your request.")
    
    def run_text_mode(self):
        """Run in text-only mode"""
        print("\n" + "="*60)
        print("🤖 Jarvis AI Assistant (Text Mode)")
        print("="*60)
        print(f"Conversations in memory: {self.memory.get_conversation_count()}")
        print("Type 'exit' to quit, 'help' for commands, 'insights' for learning data")
        print("="*60)
        
        while self.running:
            try:
                user_input = input("\n👤 You: ").strip()
                
                if not user_input:
                    continue
                
                # Handle special commands
                if user_input.lower() in ['exit', 'quit', 'bye']:
                    print("\n👋 Goodbye!")
                    break
                
                if user_input.lower() == 'help':
                    self._show_help()
                    continue
                
                if user_input.lower() == 'history':
                    self._show_history()
                    continue
                
                if user_input.lower() == 'stats':
                    self._show_stats()
                    continue
                
                if user_input.lower() == 'insights':
                    self._show_insights()
                    continue
                
                # Process command
                print("\n🔄 Processing...")
                response = self.process_command(user_input)
                print(f"\n🤖 Jarvis: {response}")
                
            except KeyboardInterrupt:
                print("\n\n👋 Goodbye!")
                break
            except Exception as e:
                logger.error(f"Error in text mode: {e}")
                print(f"\n❌ Error: {e}")
    
    def _show_help(self):
        """Show help message"""
        help_text = """
Available Commands:
  help      - Show this help message
  history   - Show recent conversation history
  stats     - Show assistant statistics
  insights  - Show learning insights and improvements
  exit      - Exit the assistant

Example Requests:
  "Check system health"
  "Move mouse to 500 300"
  "Open Google"
  "What's the weather?"
  "Show git status"
  "Search for Python tutorials"
"""
        print(help_text)
    
    def _show_history(self):
        """Show conversation history"""
        conversations = self.memory.get_recent_conversations(limit=5)
        print("\n📜 Recent Conversations:")
        print("="*60)
        for conv in conversations:
            print(f"\n👤 You: {conv['user_input']}")
            print(f"🤖 Jarvis: {conv['assistant_response'][:100]}...")
        print("="*60)
    
    def _show_stats(self):
        """Show assistant statistics"""
        total_convs = self.memory.get_conversation_count()
        preferences = self.memory.get_all_preferences()
        success_rate = self.learning.get_command_success_rate()
        
        print("\n📊 Assistant Statistics:")
        print("="*60)
        print(f"Total Conversations: {total_convs}")
        print(f"Current Session: {self.conversation_count}")
        print(f"Command Success Rate: {success_rate:.1f}%")
        print(f"Saved Preferences: {len(preferences)}")
        if preferences:
            print("\nPreferences:")
            for key, value in preferences.items():
                print(f"  - {key}: {value}")
        print("="*60)
    
    def _show_insights(self):
        """Show learning insights"""
        insights = self.learning.generate_insights()
        suggestions = self.learning.get_improvement_suggestions()
        
        print("\n🧠 Learning Insights:")
        print("="*60)
        print(f"Overall Success Rate: {insights['overall_success_rate']:.1f}%")
        print(f"Total Commands: {insights['total_commands']}")
        
        print("\nMost Used Tools:")
        for tool in insights['most_used_tools']:
            print(f"  - {tool['tool']}: {tool['usage_count']} uses ({tool['success_rate']:.1f}% success)")
        
        if insights['common_mistakes']:
            print("\nCommon Mistakes:")
            for mistake in insights['common_mistakes']:
                print(f"  - {mistake['pattern']} (x{mistake['frequency']})")
                print(f"    → {mistake['correction']}")
        
        if suggestions:
            print("\nImprovement Suggestions:")
            for suggestion in suggestions:
                print(f"  • {suggestion}")
        
        print("="*60)
    
    def shutdown(self):
        """Cleanup and shutdown"""
        logger.info("Shutting down Jarvis...")
        self.memory.close()
        self.learning.close()
        logger.info("Jarvis shutdown complete")


def main():
    """Main entry point"""
    # Check for voice mode flag
    voice_mode = '--voice' in sys.argv or '-v' in sys.argv
    
    # Check if dependencies are available
    if voice_mode:
        try:
            import speech_recognition
            import pyttsx3
        except ImportError:
            print("\n⚠️  Voice mode requires additional dependencies:")
            print("pip install SpeechRecognition pyaudio pyttsx3")
            print("\nFalling back to text mode...\n")
            voice_mode = False
    
    # Check Ollama
    try:
        from langchain_ollama import ChatOllama
        test_ollama = ChatOllama(
            model=os.getenv("OLLAMA_MODEL", "llama3.2"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        )
        test_ollama.invoke([HumanMessage(content="test")])
    except Exception as e:
        print("\n❌ Ollama not available!")
        print("Please start Ollama:")
        print("  1. ollama serve")
        print("  2. ollama pull llama3.2")
        print(f"\nError: {e}\n")
        sys.exit(1)
    
    try:
        # Initialize assistant
        assistant = JarvisAssistant(
            voice_enabled=voice_mode,
            listen_duration=int(os.getenv("LISTEN_DURATION", "300"))
        )
        
        # Run appropriate mode
        if voice_mode:
            assistant.run_voice_mode()
        else:
            assistant.run_text_mode()
        
        # Cleanup
        assistant.shutdown()
        
    except KeyboardInterrupt:
        print("\n\n👋 Interrupted. Goodbye!")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        print(f"\n❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
