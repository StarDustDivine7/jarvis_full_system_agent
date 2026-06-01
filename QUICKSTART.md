# 🚀 Quick Start Guide

Get Jarvis running in 5 minutes!

## Option 1: Automated Setup (Recommended)

```bash
# Run the setup script
./setup.sh

# Activate virtual environment
source .venv/bin/activate

# Start Jarvis
python main.py --voice

# Say "Jarvis" to activate!
```

## Option 2: Manual Setup

### 1. Install Ollama

```bash
# macOS
brew install ollama

# Linux
curl -fsSL https://ollama.com/install.sh | sh

# Start Ollama
ollama serve

# In another terminal, pull model
ollama pull llama3.2
```

### 2. Install Dependencies

```bash
# macOS - Install PortAudio
brew install portaudio

# Linux - Install PortAudio
sudo apt-get install portaudio19-dev python3-pyaudio

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install Python packages
pip install -r requirements.txt
pip install pyaudio
```

### 3. Configure

```bash
# Copy example config
cp .env.example .env

# Defaults work for most cases, no need to edit
```

### 4. Run

```bash
# Voice mode
python main.py --voice

# Text mode
python main.py
```

## First Commands to Try

Once Jarvis is running:

```
You: "Jarvis"
Jarvis: "Yes, I'm listening"

You: "What time is it?"
Jarvis: "The current time is..."

You: "Check system health"
Jarvis: "Your system is healthy..."

You: "Open Google"
Jarvis: "Opening Google..."
[Browser opens]

You: "Move mouse to 500 300"
Jarvis: "Moving mouse..."
[Mouse moves]

You: "Goodbye"
Jarvis: "Goodbye!"
```

## Troubleshooting

### Ollama Not Working

```bash
# Check if Ollama is running
ollama list

# If not, start it
ollama serve

# Pull model if needed
ollama pull llama3.2
```

### Voice Not Working

```bash
# Test microphone
python -c "import speech_recognition as sr; print('Mic OK')"

# Check permissions
# macOS: System Preferences → Security & Privacy → Microphone
```

### Import Errors

```bash
# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

## Next Steps

- Read [README.md](README.md) for full documentation
- Try different commands
- Check learning insights: Type `insights` in text mode
- Customize wake word in `main.py`

## Need Help?

1. Check `jarvis.log` for errors
2. Run `./verify_system.sh` to check setup
3. See README.md troubleshooting section

---

**Ready to go!** Say "Jarvis" and start commanding! 🎤
