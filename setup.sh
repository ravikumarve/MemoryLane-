#!/bin/bash

echo "=========================================="
echo "  Memory Retrieval System - Quick Setup"
echo "=========================================="
echo

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

echo "✓ Python found: $(python3 --version)"
echo

# Install dependencies
echo "📦 Installing Python dependencies..."
pip install -r requirements.txt

echo
echo "✓ Dependencies installed"
echo

# Check Ollama
if ! command -v ollama &> /dev/null; then
    echo "⚠️  Ollama not found."
    echo "   Download from: https://ollama.ai"
    echo "   After installing, run: ollama pull phi3"
    echo
else
    echo "✓ Ollama found: $(ollama --version)"
    echo
    echo "📥 Checking for Phi-3 model..."
    if ollama list | grep -q "phi3"; then
        echo "✓ Phi-3 model already installed"
    else
        echo "⬇️  Downloading Phi-3 model (this may take a few minutes)..."
        ollama pull phi3
    fi
fi

echo
echo "=========================================="
echo "  Setup Complete!"
echo "=========================================="
echo
echo "To run the app:"
echo "  1. Start Ollama: ollama serve"
echo "  2. In another terminal: python3 memory_app.py"
echo
echo "Place your .txt transcripts in the 'memories' folder"
echo
