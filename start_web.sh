#!/bin/bash

# AI Data Analytics - Web App Startup Script
# This script helps you start the web application easily

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║   🤖 AI-Powered Data Analysis - Web Interface           ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  No .env file found!"
    echo ""
    echo "Please create a .env file with your OpenAI API key:"
    echo "  cp .env.example .env"
    echo "  # Then edit .env and add your OPENAI_API_KEY"
    echo ""
    exit 1
fi

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source .venv/bin/activate

# Install/update dependencies
echo "📥 Installing dependencies..."
pip install -q -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 Starting web server..."
echo "   Open your browser to: http://localhost:5000"
echo ""
echo "   Press Ctrl+C to stop the server"
echo ""
echo "═══════════════════════════════════════════════════════════"
echo ""

# Start the Flask app
python app.py
