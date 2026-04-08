#!/bin/bash
# Text-to-Video Generator - Mac/Linux Startup Script

echo "==============================================="
echo "Text-to-Video Generator"
echo "==============================================="
echo ""

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Run the app
echo ""
echo "Starting application..."
echo "Open your browser and go to: http://localhost:5000"
echo ""
cd app
python main.py
