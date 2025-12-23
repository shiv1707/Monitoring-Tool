#!/bin/bash
# Start AIOps Assistant API Server
# This script starts the FastAPI server with proper environment validation

set -e

echo "🚀 Starting AIOps Assistant API Server..."

# Change to project directory
cd "$(dirname "$0")/.."

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run 'uv venv .venv' first."
    exit 1
fi

# Activate virtual environment
source .venv/bin/activate

# Start the API server directly
echo "🌐 Starting API server..."
python src/api_server.py