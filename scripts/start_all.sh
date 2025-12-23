#!/bin/bash
# Start Complete AIOps Assistant Platform
# This script starts the API server with all background services

set -e

echo "🌟 Starting Complete AIOps Assistant Platform..."

# Change to project directory
cd "$(dirname "$0")/.."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run 'uv venv .venv' first."
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "❌ .env file not found. Please copy .env.example to .env and configure it."
    exit 1
fi

# Validate environment and start all services
echo "🔍 Validating environment..."
python main.py validate

if [ $? -eq 0 ]; then
    echo "✅ Environment validation passed"
    echo "🚀 Starting complete AIOps platform (API + background services)..."
    echo "📡 API server will be available on configured port (default: 8000)"
    echo "📊 Data ingestion service will start automatically if configured"
    echo "🔄 Background tasks will be available via API"
    echo ""
    echo "🌐 Access the API at: http://localhost:8000"
    echo "📚 API documentation at: http://localhost:8000/docs"
    echo ""
    python main.py all
else
    echo "❌ Environment validation failed"
    exit 1
fi