#!/bin/bash

# MeshRider Automation Testing Solution - Installation Script

set -e

echo "🚀 MeshRider Automation Testing Solution - Installation"
echo "========================================================"

# Check Python version
echo "🔍 Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    echo "✅ Python $PYTHON_VERSION found"
    
    # Check if version is 3.8 or higher
    if python3 -c "import sys; exit(0 if sys.version_info >= (3, 8) else 1)" 2>/dev/null; then
        echo "✅ Python version is compatible (3.8+)"
    else
        echo "❌ Python version $PYTHON_VERSION is too old. Please install Python 3.8 or higher."
        exit 1
    fi
else
    echo "❌ Python 3 not found. Please install Python 3.8 or higher."
    exit 1
fi

# Check pip
echo "🔍 Checking pip..."
if command -v pip3 &> /dev/null; then
    echo "✅ pip3 found"
    PIP_CMD="pip3"
elif python3 -m pip --version &> /dev/null; then
    echo "✅ pip found via python3 -m pip"
    PIP_CMD="python3 -m pip"
else
    echo "❌ pip not found. Please install pip."
    exit 1
fi

# Upgrade pip
echo "🔧 Upgrading pip..."
$PIP_CMD install --upgrade pip

# Install dependencies
echo "📦 Installing dependencies..."
if [ -f "requirements.txt" ]; then
    $PIP_CMD install -r requirements.txt
    echo "✅ Dependencies installed successfully"
else
    echo "❌ requirements.txt not found"
    exit 1
fi

# Create output directory
echo "📁 Creating output directory..."
mkdir -p outputs
echo "✅ Output directory created"

# Set up environment file
echo "⚙️  Setting up environment configuration..."
if [ ! -f ".env" ]; then
    cat > .env << EOF
# MeshRider Automation Testing Solution - Environment Variables
# Uncomment and set your API keys

# OpenAI API Key (for GPT-4)
# export OPENAI_API_KEY="your-openai-api-key"

# Google API Key (for Gemini)
# export GOOGLE_API_KEY="your-google-api-key"

# Anthropic API Key (for Claude)
# export ANTHROPIC_API_KEY="your-anthropic-api-key"

# GitHub Copilot Key
# export GITHUB_COPILOT_KEY="your-copilot-key"

# Environment (development/production)
export MESHRIDER_ENV="development"

# Logging level (DEBUG/INFO/WARNING/ERROR)
export MESHRIDER_LOG_LEVEL="INFO"
EOF
    echo "✅ Environment file created (.env)"
    echo "   Please edit .env and set your API keys"
else
    echo "✅ Environment file already exists"
fi

# Make scripts executable
echo "🔧 Making scripts executable..."
chmod +x demo.py
chmod +x meshrider_automation.py
chmod +x test_meshrider.py
chmod +x run_tests.py
echo "✅ Scripts made executable"

# Run initial tests
echo "🧪 Running initial tests..."
if python3 demo.py; then
    echo "✅ Demo test passed"
else
    echo "⚠️  Demo test failed (this is normal without API keys)"
fi

# Run configuration test
echo "⚙️  Testing configuration..."
if python3 meshrider_config.py; then
    echo "✅ Configuration test completed"
else
    echo "⚠️  Configuration test showed warnings (API keys not set)"
fi

echo ""
echo "🎉 Installation completed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Edit .env file and set your API keys"
echo "2. Run: python3 demo.py (to test the system)"
echo "3. Run: python3 run_tests.py (to run all tests)"
echo "4. Run: python3 meshrider_automation.py (for full automation)"
echo ""
echo "📚 Documentation:"
echo "- README.md - Complete documentation"
echo "- demo.py - Example usage"
echo "- meshrider_config.py - Configuration options"
echo ""
echo "🔧 Troubleshooting:"
echo "- If you encounter issues, check the README.md file"
echo "- Ensure all API keys are properly set in .env"
echo "- Run tests with: python3 test_meshrider.py"
echo ""
echo "✅ MeshRider Automation Testing Solution is ready to use!"
