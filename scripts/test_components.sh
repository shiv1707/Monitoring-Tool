#!/bin/bash
# Test AIOps Assistant Components
# This script runs comprehensive tests on all components

set -e

echo "🧪 Testing AIOps Assistant Components..."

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

# Run comprehensive component tests
echo "🔍 Running component tests..."
python main.py test

if [ $? -eq 0 ]; then
    echo "✅ All component tests passed!"
    echo ""
    echo "🎉 Your AIOps Assistant is ready to use!"
    echo ""
    echo "Next steps:"
    echo "  • Run './scripts/start_api.sh' to start just the API server"
    echo "  • Run './scripts/start_all.sh' to start the complete platform"
    echo "  • Run './scripts/start_ingestion.sh' for data ingestion only"
    echo "  • Run './scripts/run_cmdb_sync.sh' for resource discovery"
else
    echo "❌ Component tests failed"
    echo "💡 Check your .env configuration and Azure authentication"
    exit 1
fi