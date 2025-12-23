#!/bin/bash
# Run AIOps Assistant CMDB Synchronization
# This script runs the Azure resource discovery and CMDB sync

set -e

echo "🗃️  Running AIOps Assistant CMDB Synchronization..."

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

# Check for required PostgreSQL configuration
if [ -z "$POSTGRES_HOST" ] || [ -z "$POSTGRES_USERNAME" ] || [ -z "$POSTGRES_PASSWORD" ]; then
    echo "❌ PostgreSQL configuration incomplete in .env file"
    echo "💡 Required: POSTGRES_HOST, POSTGRES_USERNAME, POSTGRES_PASSWORD"
    exit 1
fi

# Validate environment and run CMDB sync
echo "🔍 Validating environment..."
python main.py validate

if [ $? -eq 0 ]; then
    echo "✅ Environment validation passed"
    echo "🔄 Running CMDB synchronization..."
    python main.py cmdb
else
    echo "❌ Environment validation failed"
    exit 1
fi