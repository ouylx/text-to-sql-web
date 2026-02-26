#!/bin/bash

echo "Running tests..."

# Activate virtual environment
source venv/bin/activate

# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest tests/ -v

echo "Tests completed."
