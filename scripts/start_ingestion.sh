#!/bin/bash
# Start AIOps Assistant Data Ingestion Service
# This script starts the Event Hub data ingestion pipeline

set -e

echo "📊 Starting AIOps Assistant Data Ingestion Service..."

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

# Check for required Event Hub configuration
if [ -z "$EVENTHUB_CONNECTION_STRING" ]; then
    echo "❌ EVENTHUB_CONNECTION_STRING not set in .env file"
    echo "💡 This service requires Event Hub configuration for data ingestion"
    exit 1
fi

# Validate environment and start ingestion service
echo "🔍 Validating environment..."
python main.py validate

if [ $? -eq 0 ]; then
    echo "✅ Environment validation passed"
    echo "📥 Starting data ingestion service..."
    python main.py ingestion
else
    echo "❌ Environment validation failed"
    exit 1
fi