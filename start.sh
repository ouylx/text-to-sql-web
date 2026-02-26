#!/bin/bash

echo "Starting Text-to-SQL Agent..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "Please edit .env file with your configuration before running the application."
    exit 1
fi

# Create necessary directories
mkdir -p logs data/faiss_index

# Start the application
echo "Starting FastAPI server..."
python main.py
