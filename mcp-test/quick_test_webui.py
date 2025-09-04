#!/usr/bin/env python3
"""
Quick MeshRider MCP Foundation Test with Web UI

A simplified version that runs the MCP Foundation test and opens web UI
"""

import asyncio
import subprocess
import webbrowser
import time
import sys
import os

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def run_mcp_foundation():
    """Run the MCP Foundation test suite"""
    print("🚀 Running MeshRider MCP Foundation Test Suite...")
    print("=" * 50)
    
    try:
        # Run the MCP Foundation main script
        result = subprocess.run([
            sys.executable, "meshrider_mcp/main.py", "--demo"
        ], capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("✅ MCP Foundation test completed successfully!")
            return True
        else:
            print("❌ MCP Foundation test failed!")
            print("STDOUT:", result.stdout)
            print("STDERR:", result.stderr)
            return False
            
    except subprocess.TimeoutExpired:
        print("⏰ Test execution timed out!")
        return False
    except Exception as e:
        print(f"❌ Error running test: {e}")
        return False

def start_web_dashboard():
    """Start the web dashboard"""
    print("\n🌐 Starting Web Dashboard...")
    
    try:
        # Start web dashboard in background
        process = subprocess.Popen([
            sys.executable, "web_dashboard.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait for server to start
        time.sleep(3)
        
        # Open web browser
        webbrowser.open("http://localhost:5000")
        print("✅ Web dashboard started and browser opened!")
        print("📊 Dashboard URL: http://localhost:5000")
        print("🔧 Press Ctrl+C to stop the web server")
        
        # Keep running
        try:
            process.wait()
        except KeyboardInterrupt:
            print("\n🛑 Stopping web server...")
            process.terminate()
            process.wait()
            print("✅ Web server stopped")
            
    except Exception as e:
        print(f"❌ Error starting web dashboard: {e}")

def main():
    """Main function"""
    print("🚀 MeshRider MCP Foundation - Quick Test with Web UI")
    print("=" * 60)
    
    # Step 1: Run the test suite
    if run_mcp_foundation():
        # Step 2: Start web dashboard
        start_web_dashboard()
    else:
        print("❌ Test execution failed. Web UI not started.")
        sys.exit(1)

if __name__ == "__main__":
    main()
