#!/bin/bash
# Setup AIOps Assistant Development Environment
# This script sets up the complete development environment

set -e

echo "⚙️  Setting up AIOps Assistant Development Environment..."

# Change to project directory
cd "$(dirname "$0")/.."

echo "📦 Creating virtual environment with UV..."
if [ ! -d ".venv" ]; then
    uv venv .venv
    echo "✅ Virtual environment created"
else
    echo "✅ Virtual environment already exists"
fi

# Activate virtual environment
source .venv/bin/activate

echo "📚 Installing dependencies..."
uv pip install -r requirements.txt

echo "📝 Setting up environment configuration..."
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "✅ Created .env file from template"
    echo "⚠️  Please edit .env file with your Azure configuration"
else
    echo "✅ .env file already exists"
fi

echo "🔍 Validating setup..."
python main.py validate

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 Development environment setup complete!"
    echo ""
    echo "📋 Configuration checklist:"
    echo "  1. ✅ Virtual environment created"
    echo "  2. ✅ Dependencies installed"
    echo "  3. ✅ Environment file created"
    echo "  4. ✅ Azure connectivity tested"
    echo ""
    echo "🚀 You can now start the application:"
    echo "  • Run './scripts/test_components.sh' to run tests"
    echo "  • Run './scripts/start_api.sh' to start the API server"
    echo "  • Run './scripts/start_all.sh' to start the complete platform"
    echo ""
    echo "📚 Documentation:"
    echo "  • API docs: http://localhost:8000/docs (when running)"
    echo "  • README.md for detailed setup instructions"
else
    echo ""
    echo "⚠️  Setup completed but validation failed"
    echo "💡 Please check your .env file configuration"
    echo "📖 See .env.example for required environment variables"
fi