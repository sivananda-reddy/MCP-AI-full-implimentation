#!/bin/bash

# MeshRider Test Results Web Dashboard Starter

echo "🌐 MeshRider Test Results Web Dashboard"
echo "========================================"

# Check if Flask is installed
if ! python3 -c "import flask" 2>/dev/null; then
    echo "📦 Installing Flask..."
    pip3 install flask
fi

# Check if web dashboard is already running
if curl -s http://localhost:5000 >/dev/null 2>&1; then
    echo "✅ Web dashboard is already running!"
    echo ""
    echo "📊 Access your dashboard at:"
    echo "   🌐 http://localhost:5000"
    echo "   🌐 http://127.0.0.1:5000"
    echo ""
    echo "🔧 To stop the dashboard, press Ctrl+C in the terminal where it's running"
    echo "   or run: pkill -f web_dashboard.py"
    exit 0
fi

# Start the web dashboard
echo "🚀 Starting web dashboard..."
echo "📊 Dashboard will be available at: http://localhost:5000"
echo "🔧 Press Ctrl+C to stop the server"
echo ""

# Run the dashboard
python3 web_dashboard.py
