#!/bin/bash
# DCU Quran Translator — Web UI Launcher
# Run this on your laptop to start the local web interface.

cd "$(dirname "$0")"

if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

source .venv/bin/activate

# Ensure Flask is installed
if ! python -c "import flask" 2>/dev/null; then
    echo "Installing Flask..."
    pip install flask
fi

echo "Starting DCU Quran Translator Web UI..."
python ui/app.py
