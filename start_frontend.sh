#!/bin/bash

# Activate virtual environment
source venv/bin/activate

# Add project root to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"

# Install dependencies if needed
pip install fastapi uvicorn python-multipart 2>/dev/null

# Start frontend server
echo "🚀 Starting Fitness AI Coach Web Frontend..."
echo "📍 Visit: http://localhost:8002"
echo ""
python frontend_web/frontend.py
