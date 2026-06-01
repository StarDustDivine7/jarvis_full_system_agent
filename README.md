# 🤖 Jarvis - AI Voice Assistant

> Your personal AI assistant with continuous listening, self-improvement, and complete system control

## ✨ Features

### 🎤 Voice Control
- **Continuous Listening**: Stays active for 5 minutes after wake word
- **Background Noise Handling**: Advanced noise filtering
- **Natural Conversation**: Multiple commands in one session
- **Wake Word**: Say "Jarvis" to activate

### 🧠 Intelligence
- **Powered by Ollama**: Local AI model (llama3.2)
- **Context Awareness**: Remembers conversations and preferences
- **Self-Improvement**: Learns from interactions
- **Multi-Step Reasoning**: Handles complex tasks

### 🛠️ Capabilities
- **System Control**: Monitor CPU, memory, disk, processes
- **Mouse Control**: Move cursor, click, drag, scroll
- **Browser Control**: Click on pages, scroll, navigate, control YouTube
- **File Operations**: Read, write, modify files
- **Git Operations**: Status, commit, push, pull, branch
- **Web Control**: Open browser, search, YouTube
- **Shell Commands**: Execute safe system commands
- **Task Automation**: Chain multiple operations

### 📊 Learning System
- Tracks command success rates
- Identifies common mistakes
- Generates improvement suggestions
- Adapts to your usage patterns

## 🚀 Quick Start

### 1. Prerequisites

```bash
# macOS
brew install ollama portaudio

# Linux
sudo apt-get install portaudio19-dev
```

### 2. Install Ollama Model

```bash
# Start Ollama service
ollama serve

# In another terminal, pull the model
ollama pull llama3.2
```

### 3. Install Python Dependencies

```bash
# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install PyAudio (macOS)
pip install pyaudio

# Install PyAudio (Linux)
sudo apt-get install python3-pyaudio
```

### 4. Configure

```bash
# Copy example config
cp .env.example .env

# Edit if needed (defaults work for most cases)
nano .env
```

### 5. Run Jarvis

```bash
# Voice mode (recommended)
python main.py --voice

# Text mode
python main.py
```

## 💬 How to Use

### Voice Mode

1. **Start the assistant**:
   ```bash
   python main.py --voice
   ```

2. **Activate with wake word**:
   ```
   You: "Jarvis"
   Jarvis: "Yes, I'm listening"
   ```

3. **Give commands** (you have 5 minutes):
   ```
   You: "What time is it?"
   Jarvis: "The current time is 3:45 PM"
   
   You: "Check system health"
   Jarvis: "Your system is healthy. CPU at 25%, memory at 45%"
   
   You: "Open Google"
   Jarvis: "Opening Google in your browser"
   [Browser opens]
   
   You: "Move mouse to center of screen"
   Jarvis: "Moving mouse to position 960, 540"
   [Mouse moves]
   ```

4. **End session**:
   ```
   You: "Goodbye"
   Jarvis: "Goodbye!"
   ```

### Text Mode

```bash
python main.py
```

Type commands directly:
```
👤 You: check system health
🤖 Jarvis: Your system is healthy...

👤 You: insights
🧠 Learning Insights:
Overall Success Rate: 95.2%
...
```

## 🎯 Example Commands

### System Monitoring
```
"Check system health"
"What's the CPU usage?"
"Show memory usage"
"List all running processes"
"Kill process 1234"
```

### Mouse Control
```
"Move mouse to 500 300"
"Click left mouse button"
"Double click"
"Scroll up"
"Get mouse position"
```

### Browser & YouTube Control
```
"Open YouTube and play Bollywood music"
"I don't like this song, play another one"
"Scroll down to see more videos"
"Go back"
"Play first video"
"Pause"
"Volume up"
"Fullscreen"
"Next video"
```

### File Operations
```
"Read the file config.py"
"Create a file called test.txt with content Hello World"
"List all Python files"
```

### Web & Search
```
"Open Google"
"Search for Python tutorials"
```

### Git Operations
```
"Show git status"
"What branch am I on?"
"Commit all changes with message Update"
"Push to remote"
```

### Complex Tasks
```
"Open YouTube, search for meditation music, play first video, and make it fullscreen"
"Check system health and if CPU is high, list top processes"
```

## 📁 Project Structure

```
jarvis/
├── main.py                      # Main entry point
│
├── voice/                       # Voice components
│   ├── continuous_listener.py  # Continuous listening mode
│   ├── text_to_speech.py       # TTS engine
│   └── reliable_tts.py          # TTS with retry logic
│
├── memory/                      # Memory & learning
│   ├── conversation_memory.py  # Conversation storage
│   ├── self_improvement.py     # Learning system
│   ├── conversations.db         # SQLite database
│   └── learning.db              # Learning database
│
├── tools/                       # 55+ tools
│   ├── mouse_control.py         # Mouse operations (6 tools)
│   ├── browser_control.py       # Browser interaction (17 tools)
│   ├── system/                  # System monitoring
│   ├── dev/                     # Git operations
│   └── *.py                     # Other tools
│
├── requirements.txt             # Dependencies
├── .env                         # Configuration
├── README.md                    # This file
├── BROWSER_CONTROL_GUIDE.md     # Browser control guide
└── jarvis.log                   # Log file
```

## 🔧 Configuration

Edit `.env` file:

```bash
# Ollama Model
OLLAMA_MODEL=llama3.2              # or llama3.1, mistral, etc.
OLLAMA_BASE_URL=http://localhost:11434

# Voice Settings
TTS_MAX_RETRIES=3                  # TTS retry attempts
LISTEN_DURATION=300                # Continuous listening duration (5 min)
```

## 🧠 Learning System

Jarvis learns from every interaction:

### View Learning Insights

```bash
# In text mode
👤 You: insights

# Shows:
# - Overall success rate
# - Most used tools
# - Common mistakes
# - Improvement suggestions
```

### What It Tracks

- Command success/failure rates
- Tool usage patterns
- Common mistakes and corrections
- Execution times
- User feedback

### Self-Improvement

Jarvis automatically:
- Identifies low-performing tools
- Suggests improvements
- Learns from corrections
- Adapts to your usage patterns

## 🎓 Advanced Usage

### Custom Wake Word

Edit `main.py`:
```python
assistant = JarvisAssistant(
    voice_enabled=True,
    wake_word="computer"  # Change this
)
```

### Adjust Listening Duration

```bash
# In .env
LISTEN_DURATION=600  # 10 minutes
```

### Adjust Voice Settings

Edit `voice/text_to_speech.py`:
```python
TextToSpeech(
    rate=175,    # Speech speed (words per minute)
    volume=0.9   # Volume (0.0 to 1.0)
)
```

### Use Different Ollama Model

```bash
# Pull a different model
ollama pull mistral

# Update .env
OLLAMA_MODEL=mistral
```

## 🐛 Troubleshooting

### Ollama Not Running

```bash
# Start Ollama
ollama serve

# In another terminal
ollama pull llama3.2
```

### Voice Recognition Issues

1. **Check microphone permissions**:
   - macOS: System Preferences → Security & Privacy → Microphone
   - Ensure Terminal/Python has access

2. **Test microphone**:
   ```bash
   python -c "import speech_recognition as sr; r=sr.Recognizer(); m=sr.Microphone(); print('Microphone working!')"
   ```

3. **Adjust for noise**:
   - Speak clearly and loudly
   - Reduce background noise
   - Wait for "Yes, I'm listening" to finish

### TTS Not Working

```bash
# Test TTS
python -c "import pyttsx3; e=pyttsx3.init(); e.say('test'); e.runAndWait()"

# If fails on macOS
brew install portaudio
pip install --upgrade pyttsx3
```

### Mouse Control Not Working

```bash
# Install PyAutoGUI
pip install pyautogui

# Test
python -c "import pyautogui; print(pyautogui.position())"
```

## 📊 Commands Reference

### Text Mode Commands

| Command | Description |
|---------|-------------|
| `help` | Show help message |
| `history` | Show recent conversations |
| `stats` | Show statistics |
| `insights` | Show learning insights |
| `exit` | Exit Jarvis |

### Voice Mode

- Say **"Jarvis"** to activate
- Say **"goodbye"** or **"stop listening"** to end session
- Press **Ctrl+C** to exit completely

## 🔒 Safety Features

- ✅ Cannot kill critical system processes
- ✅ Validates all shell commands
- ✅ Asks confirmation for dangerous operations
- ✅ Mouse failsafe (move to corner to abort)
- ✅ Logs all activities
- ✅ Local AI (no data sent to cloud)

## 🚀 Performance

### Response Times
- Wake word detection: < 1 second
- Command recognition: 2-5 seconds
- Command processing: 1-3 seconds (depends on complexity)
- TTS output: Immediate
- Total interaction: 5-10 seconds

### Resource Usage
- Memory: ~200-500 MB (with Ollama)
- CPU: 5-15% idle, 30-60% during processing
- Disk: ~2 GB (Ollama model)

## 🎯 Use Cases

### For Developers
- Voice-controlled development workflow
- Hands-free coding assistance
- Automated git operations
- System monitoring while coding

### For Power Users
- Voice-controlled system management
- Automated task execution
- Quick information lookup
- Hands-free computer control

### For Everyone
- Natural language computer control
- Voice-activated assistance
- Persistent memory of interactions
- Personalized responses

## 📈 Roadmap

### Planned Features
- [ ] Multi-language support
- [ ] Custom voice profiles
- [ ] Plugin system
- [ ] Mobile app integration
- [ ] Cloud sync (optional)
- [ ] Advanced automation workflows
- [ ] Integration with smart home devices

## 🤝 Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

MIT License - Use freely, modify as needed

## 🙏 Acknowledgments

- Ollama for local AI
- LangChain for agent framework
- SpeechRecognition for voice input
- pyttsx3 for text-to-speech

## 📞 Support

Having issues? Check:
1. **Troubleshooting section** above
2. **Log file**: `jarvis.log`
3. **Test Ollama**: `ollama list`
4. **Test voice**: Run verification script

## 🎉 Get Started Now!

```bash
# 1. Start Ollama
ollama serve

# 2. In another terminal
ollama pull llama3.2

# 3. Run Jarvis
source .venv/bin/activate
python main.py --voice

# 4. Say "Jarvis" and start talking!
```

---

**Your personal AI assistant is ready!** 🚀

Say "Jarvis" and experience the future of voice control!
