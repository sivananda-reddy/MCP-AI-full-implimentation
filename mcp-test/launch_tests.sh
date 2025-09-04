#!/bin/bash

# MeshRider MCP Foundation Test Launcher with Auto Web UI
# This script runs the complete test suite and automatically opens a web UI

echo "🚀 MeshRider MCP Foundation Test Launcher"
echo "=========================================="
echo ""

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed or not in PATH"
    exit 1
fi

# Check if required packages are installed
echo "📦 Checking dependencies..."
if ! python3 -c "import flask" 2>/dev/null; then
    echo "📦 Installing Flask..."
    pip3 install flask
fi

if ! python3 -c "import requests" 2>/dev/null; then
    echo "📦 Installing requests..."
    pip3 install requests
fi

echo "✅ Dependencies checked"
echo ""

# Make the script executable
chmod +x run_tests_with_webui.py

# Run the test suite with web UI
echo "🚀 Starting MeshRider MCP Foundation Test Suite..."
echo "📊 Web UI will automatically open after test completion"
echo "🔧 Press Ctrl+C to stop the web server"
echo ""

python3 run_tests_with_webui.py

echo ""
echo "✅ Test execution completed!"
