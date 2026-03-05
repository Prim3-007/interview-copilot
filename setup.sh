#!/bin/bash
set -e

echo ""
echo "🚀 Interview Copilot — Setup"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Check Python version
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required. Install it from https://python.org"
    exit 1
fi

PYTHON_VERSION=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
echo "✓ Python $PYTHON_VERSION detected"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "→ Creating virtual environment..."
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment exists"
fi

# Activate
source venv/bin/activate
echo "✓ Virtual environment activated"

# Install dependencies
echo "→ Installing dependencies..."
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "✓ Dependencies installed"

# Pre-download HuggingFace models
echo "→ Downloading NLP models from HuggingFace (~80MB)..."
python3 -c "
from sentence_transformers import SentenceTransformer
print('  ↓ Downloading all-MiniLM-L6-v2...')
model = SentenceTransformer('all-MiniLM-L6-v2')
print('  ✓ Model ready')
"
echo "✓ Models downloaded"

# Create output directory
mkdir -p output
echo "✓ Output directory ready"

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ Setup complete!"
echo ""
echo "To start the app:"
echo "  source venv/bin/activate"
echo "  python3 app.py"
echo ""
echo "Then open http://localhost:5001"
echo ""
