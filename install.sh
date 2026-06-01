#!/bin/bash
# Installation script for AI Voice Assistant

echo "🚀 Installing AI Voice Assistant..."
echo ""

# Check if virtual environment is activated
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "⚠️  Virtual environment not activated"
    echo "Run: source .venv/bin/activate"
    echo ""
    read -p "Activate now? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        source .venv/bin/activate
    else
        echo "Please activate virtual environment first"
        exit 1
    fi
fi

echo "✓ Virtual environment active"
echo ""

# Install core dependencies (without pyaudio)
echo "📦 Installing core dependencies..."
pip install langgraph langchain-groq langchain-core langchain langchain-openai openai python-dotenv requests duckduckgo-search pyautogui psutil SpeechRecognition pyttsx3

if [ $? -eq 0 ]; then
    echo "✓ Core dependencies installed"
else
    echo "❌ Failed to install dependencies"
    exit 1
fi

echo ""
echo "🎤 Installing voice support (optional)..."
echo ""

# Check if PortAudio is installed
if brew list portaudio &>/dev/null; then
    echo "✓ PortAudio already installed"
else
    echo "Installing PortAudio..."
    brew install portaudio
fi

# Try to install pyaudio
echo "Installing PyAudio..."
CFLAGS="-I/opt/homebrew/include" LDFLAGS="-L/opt/homebrew/lib" pip install pyaudio

if [ $? -eq 0 ]; then
    echo "✓ PyAudio installed - Voice mode available!"
    VOICE_MODE=true
else
    echo "⚠️  PyAudio installation failed"
    echo "   You can still use text mode"
    VOICE_MODE=false
fi

echo ""
echo "="*60
echo "✅ Installation Complete!"
echo "="*60
echo ""

# Check for API key
if [ -f .env ]; then
    if grep -q "GROQ_API_KEY" .env; then
        echo "✓ API key found in .env"
    else
        echo "⚠️  Add GROQ_API_KEY to .env file"
    fi
else
    echo "⚠️  Create .env file with GROQ_API_KEY"
fi

echo ""
echo "🚀 Ready to use!"
echo ""

if [ "$VOICE_MODE" = true ]; then
    echo "Run in voice mode: python main.py --voice"
fi
echo "Run in text mode:  python main.py"
echo ""
