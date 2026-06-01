#!/bin/bash

# Jarvis Setup Script
# Automated setup for the Jarvis AI Voice Assistant

set -e  # Exit on error

echo "=================================="
echo "Jarvis AI Assistant - Setup"
echo "=================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check OS
OS="$(uname -s)"
echo "Detected OS: $OS"
echo ""

# Step 1: Check Python
echo "1. Checking Python..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | awk '{print $2}')
    echo -e "${GREEN}✓${NC} Python $PYTHON_VERSION found"
else
    echo -e "${RED}✗${NC} Python 3 not found"
    echo "Please install Python 3.9 or higher"
    exit 1
fi

# Step 2: Check/Install Ollama
echo ""
echo "2. Checking Ollama..."
if command -v ollama &> /dev/null; then
    echo -e "${GREEN}✓${NC} Ollama installed"
else
    echo -e "${YELLOW}⚠${NC} Ollama not found"
    echo "Installing Ollama..."
    
    if [ "$OS" = "Darwin" ]; then
        # macOS
        if command -v brew &> /dev/null; then
            brew install ollama
        else
            echo "Please install Homebrew first: https://brew.sh"
            exit 1
        fi
    elif [ "$OS" = "Linux" ]; then
        # Linux
        curl -fsSL https://ollama.com/install.sh | sh
    else
        echo "Please install Ollama manually: https://ollama.com"
        exit 1
    fi
fi

# Step 3: Check/Install PortAudio
echo ""
echo "3. Checking PortAudio (for microphone)..."
if [ "$OS" = "Darwin" ]; then
    if brew list portaudio &> /dev/null; then
        echo -e "${GREEN}✓${NC} PortAudio installed"
    else
        echo "Installing PortAudio..."
        brew install portaudio
    fi
elif [ "$OS" = "Linux" ]; then
    if dpkg -l | grep -q portaudio19-dev; then
        echo -e "${GREEN}✓${NC} PortAudio installed"
    else
        echo "Installing PortAudio..."
        sudo apt-get update
        sudo apt-get install -y portaudio19-dev python3-pyaudio
    fi
fi

# Step 4: Create virtual environment
echo ""
echo "4. Setting up Python virtual environment..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
    echo -e "${GREEN}✓${NC} Virtual environment created"
else
    echo -e "${GREEN}✓${NC} Virtual environment already exists"
fi

# Activate virtual environment
source .venv/bin/activate

# Step 5: Install Python dependencies
echo ""
echo "5. Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt
echo -e "${GREEN}✓${NC} Dependencies installed"

# Step 6: Install PyAudio
echo ""
echo "6. Installing PyAudio..."
pip install pyaudio
if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} PyAudio installed"
else
    echo -e "${YELLOW}⚠${NC} PyAudio installation failed"
    echo "You may need to install it manually"
fi

# Step 7: Setup Ollama model
echo ""
echo "7. Setting up Ollama model..."
echo "Starting Ollama service..."

# Start Ollama in background
if [ "$OS" = "Darwin" ]; then
    # macOS - use brew services
    brew services start ollama
    sleep 3
elif [ "$OS" = "Linux" ]; then
    # Linux - start as background process
    ollama serve > /dev/null 2>&1 &
    sleep 3
fi

# Pull model
echo "Pulling llama3.2 model (this may take a few minutes)..."
ollama pull llama3.2

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} Ollama model ready"
else
    echo -e "${RED}✗${NC} Failed to pull model"
    echo "Please run manually: ollama pull llama3.2"
fi

# Step 8: Create .env file
echo ""
echo "8. Creating configuration file..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo -e "${GREEN}✓${NC} Configuration file created"
else
    echo -e "${GREEN}✓${NC} Configuration file already exists"
fi

# Step 9: Test installation
echo ""
echo "9. Testing installation..."

# Test Ollama
echo "Testing Ollama..."
if ollama list | grep -q "llama3.2"; then
    echo -e "${GREEN}✓${NC} Ollama working"
else
    echo -e "${RED}✗${NC} Ollama test failed"
fi

# Test Python imports
echo "Testing Python imports..."
python3 -c "
import speech_recognition
import pyttsx3
import pyautogui
from langchain_ollama import ChatOllama
print('All imports successful')
" 2>/dev/null

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓${NC} Python modules working"
else
    echo -e "${YELLOW}⚠${NC} Some Python modules may have issues"
fi

# Final message
echo ""
echo "=================================="
echo "Setup Complete!"
echo "=================================="
echo ""
echo "To start Jarvis:"
echo "  1. source .venv/bin/activate"
echo "  2. python main.py --voice"
echo ""
echo "Then say 'Jarvis' to activate!"
echo ""
echo "For text mode: python main.py"
echo ""
echo "Need help? Check README.md"
echo ""
