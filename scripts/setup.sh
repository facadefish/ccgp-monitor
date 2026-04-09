#!/bin/bash
# CCGP Monitor — Environment Setup
set -e
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/venv"

echo "🔧 Creating virtual environment..."
python3 -m venv "$VENV_DIR"
source "$VENV_DIR/bin/activate"

echo "📦 Installing dependencies..."
pip install --quiet requests beautifulsoup4 lxml pyyaml

echo ""
echo "✅ Setup complete!"
echo ""
echo "Usage:"
echo "  cd $SCRIPT_DIR/ccgp_monitor"
echo "  source $VENV_DIR/bin/activate"
echo "  python3 main.py --help"
