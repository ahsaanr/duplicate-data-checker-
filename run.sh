#!/bin/bash

# Duplicate Data Checker - Quick Start Script

echo "🚀 Starting Duplicate Data Checker..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Virtual environment not found. Creating one..."
    python3 -m venv venv

    if [ $? -ne 0 ]; then
        echo "❌ Failed to create virtual environment."
        echo "💡 Try: sudo apt install python3-venv"
        exit 1
    fi

    echo "✅ Virtual environment created"
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if dependencies are installed
if ! python -c "import streamlit" 2>/dev/null; then
    echo "📥 Installing dependencies..."
    pip install -r requirements.txt

    if [ $? -ne 0 ]; then
        echo "❌ Failed to install dependencies"
        exit 1
    fi

    echo "✅ Dependencies installed"
fi

# Run the application
echo ""
echo "✨ Launching Duplicate Data Checker..."
echo "📊 The app will open in your browser at http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop the application"
echo ""

streamlit run app.py
