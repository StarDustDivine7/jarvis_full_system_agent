#!/bin/bash

# System Verification Script
# Verifies all components of Jarvis AI Assistant

echo "=================================="
echo "Jarvis AI Assistant - System Check"
echo "=================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

ERRORS=0

# Check Python version
echo "1. Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    echo -e "${GREEN}✓${NC} Python $PYTHON_VERSION found"
else
    echo -e "${RED}✗${NC} Python not found"
    ERRORS=$((ERRORS + 1))
fi

# Check virtual environment
echo ""
echo "2. Checking virtual environment..."
if [ -d ".venv" ]; then
    echo -e "${GREEN}✓${NC} Virtual environment exists"
else
    echo -e "${RED}✗${NC} Virtual environment not found"
    echo "   Run: python3 -m venv .venv"
    ERRORS=$((ERRORS + 1))
fi

# Activate virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Check Ollama
echo ""
echo "3. Checking Ollama..."
if command -v ollama &> /dev/null; then
    echo -e "${GREEN}✓${NC} Ollama installed"
    
    # Check if Ollama is running
    if ollama list &> /dev/null; then
        echo -e "${GREEN}✓${NC} Ollama service running"
        
        # Check for llama3.2 model
        if ollama list | grep -q "llama3.2"; then
            echo -e "${GREEN}✓${NC} llama3.2 model available"
        else
            echo -e "${RED}✗${NC} llama3.2 model not found"
            echo "   Run: ollama pull llama3.2"
            ERRORS=$((ERRORS + 1))
        fi
    else
        echo -e "${RED}✗${NC} Ollama service not running"
        echo "   Run: ollama serve"
        ERRORS=$((ERRORS + 1))
    fi
else
    echo -e "${RED}✗${NC} Ollama not installed"
    echo "   macOS: brew install ollama"
    echo "   Linux: curl -fsSL https://ollama.com/install.sh | sh"
    ERRORS=$((ERRORS + 1))
fi

# Check Python packages
echo ""
echo "4. Checking Python packages..."
REQUIRED_PACKAGES=("langchain" "langchain-ollama" "SpeechRecognition" "pyttsx3" "pyautogui" "psutil")
ALL_INSTALLED=true

for package in "${REQUIRED_PACKAGES[@]}"; do
    if python3 -c "import ${package//-/_}" 2>/dev/null; then
        echo -e "${GREEN}✓${NC} $package installed"
    else
        echo -e "${RED}✗${NC} $package not installed"
        ALL_INSTALLED=false
        ERRORS=$((ERRORS + 1))
    fi
done

if [ "$ALL_INSTALLED" = false ]; then
    echo ""
    echo -e "${YELLOW}Run: pip install -r requirements.txt${NC}"
fi

# Check .env file
echo ""
echo "5. Checking configuration..."
if [ -f ".env" ]; then
    echo -e "${GREEN}✓${NC} .env file exists"
else
    echo -e "${YELLOW}⚠${NC} .env file not found (optional)"
    echo "   Copy: cp .env.example .env"
fi

# Check core files
echo ""
echo "6. Checking core files..."
CORE_FILES=(
    "main.py"
    "voice/continuous_listener.py"
    "voice/text_to_speech.py"
    "voice/reliable_tts.py"
    "memory/conversation_memory.py"
    "memory/self_improvement.py"
    "tools/mouse_control.py"
)

for file in "${CORE_FILES[@]}"; do
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓${NC} $file exists"
    else
        echo -e "${RED}✗${NC} $file not found"
        ERRORS=$((ERRORS + 1))
    fi
done

# Test TTS
echo ""
echo "7. Testing TTS..."
python3 -c "import pyttsx3; e=pyttsx3.init(); e.say('System check'); e.runAndWait()" 2>/dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} TTS working (you should hear 'System check')"
else
    echo -e "${RED}✗${NC} TTS failed"
    echo "   macOS: brew install portaudio"
    echo "   Linux: sudo apt-get install portaudio19-dev"
    ERRORS=$((ERRORS + 1))
fi

# Test microphone
echo ""
echo "8. Testing microphone..."
python3 -c "import speech_recognition as sr; r=sr.Recognizer(); m=sr.Microphone(); print('Microphone OK')" 2>/dev/null
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} Microphone accessible"
else
    echo -e "${RED}✗${NC} Microphone not accessible"
    echo "   Check system permissions"
    ERRORS=$((ERRORS + 1))
fi

# Test Ollama connection
echo ""
echo "9. Testing Ollama connection..."
python3 -c "
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage
llm = ChatOllama(model='llama3.2', base_url='http://localhost:11434')
response = llm.invoke([HumanMessage(content='test')])
print('Ollama connection OK')
" 2>/dev/null

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} Ollama connection working"
else
    echo -e "${RED}✗${NC} Ollama connection failed"
    echo "   Make sure Ollama is running: ollama serve"
    ERRORS=$((ERRORS + 1))
fi

# Summary
echo ""
echo "=================================="
if [ $ERRORS -eq 0 ]; then
    echo -e "${GREEN}✓ All checks passed!${NC}"
    echo "=================================="
    echo ""
    echo "Ready to start Jarvis:"
    echo "  source .venv/bin/activate"
    echo "  python main.py --voice"
    echo ""
    echo "Say 'Jarvis' to activate!"
else
    echo -e "${RED}✗ Found $ERRORS error(s)${NC}"
    echo "=================================="
    echo ""
    echo "Please fix the errors above before running Jarvis."
    echo "See README.md for detailed setup instructions."
fi
echo ""
