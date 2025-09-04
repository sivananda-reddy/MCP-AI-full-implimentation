#!/usr/bin/env python3
"""
MeshRider MCP Foundation Test Runner with Auto Web UI

This script runs the complete MCP Foundation test suite and automatically
opens a web UI to display the pass/fail report with detailed results.
"""

import asyncio
import logging
import json
import subprocess
import webbrowser
import time
import os
import sys
from datetime import datetime
from typing import Dict, Any
import threading
import signal

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from meshrider_mcp.core.orchestrator import (
    ClaudeCodeMCPOrchestrator,
    TestConfiguration,
    OrchestrationMode
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('meshrider_test_run.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class TestRunnerWithWebUI:
    """Test runner that automatically opens web UI with results"""
    
    def __init__(self):
        self.web_server_process = None
        self.test_results = None
        self.web_server_port = 5000
        self.web_server_url = f"http://localhost:{self.web_server_port}"
    
    async def run_complete_test_suite(self) -> Dict[str, Any]:
        """Run the complete MCP Foundation test suite"""
        logger.info("🚀 Starting MeshRider MCP Foundation Test Suite")
        logger.info("=" * 60)
        
        # Configure the test suite
        config = TestConfiguration(
            mode=OrchestrationMode.MULTI_AI_CONSENSUS,
            ai_models=["gpt4", "gemini", "claude", "copilot"],
            mcp_tools=["playwright", "ssh_meshrider_001", "rf_validation"],
            validation_threshold=0.8,
            max_retries=3,
            timeout=300
        )
        
        # Initialize the orchestrator
        orchestrator = ClaudeCodeMCPOrchestrator(config)
        
        try:
            # Run the complete test suite
            results = await orchestrator.run_complete_test_suite()
            
            # Save results to file
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            results_file = f"meshrider_test_results_{timestamp}.json"
            
            with open(results_file, "w") as f:
                json.dump(results, f, indent=2, default=str)
            
            logger.info(f"💾 Test results saved to: {results_file}")
            
            # Print summary
            summary = results.get("results", {}).get("summary", {})
            print("\n" + "="*60)
            print("📊 TEST EXECUTION SUMMARY")
            print("="*60)
            print(f"   📱 Total Devices: {len(results.get('devices', []))}")
            print(f"   🎯 Total Scenarios: {summary.get('total_scenarios', 0)}")
            print(f"   ✅ Passed Scenarios: {summary.get('passed_scenarios', 0)}")
            print(f"   ❌ Failed Scenarios: {summary.get('failed_scenarios', 0)}")
            print(f"   📈 Success Rate: {summary.get('success_rate', 0):.1%}")
            print(f"   🏆 Overall Status: {summary.get('overall_status', 'UNKNOWN')}")
            print("="*60)
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Test suite execution failed: {e}")
            raise
    
    def start_web_server(self):
        """Start the web dashboard server"""
        logger.info("🌐 Starting web dashboard server...")
        
        try:
            # Start the web server in a separate process
            self.web_server_process = subprocess.Popen(
                [sys.executable, "web_dashboard.py"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            
            # Wait for server to start
            time.sleep(3)
            
            # Check if server is running
            if self.is_server_running():
                logger.info(f"✅ Web dashboard started successfully!")
                logger.info(f"📊 Dashboard URL: {self.web_server_url}")
                return True
            else:
                logger.error("❌ Failed to start web dashboard server")
                return False
                
        except Exception as e:
            logger.error(f"❌ Error starting web server: {e}")
            return False
    
    def is_server_running(self) -> bool:
        """Check if the web server is running"""
        try:
            import requests
            response = requests.get(self.web_server_url, timeout=5)
            return response.status_code == 200
        except:
            return False
    
    def open_web_browser(self):
        """Open the web browser to display results"""
        logger.info("🌐 Opening web browser...")
        
        try:
            # Wait a bit more for server to be fully ready
            time.sleep(2)
            
            # Open the web browser
            webbrowser.open(self.web_server_url)
            logger.info(f"✅ Web browser opened: {self.web_server_url}")
            
        except Exception as e:
            logger.error(f"❌ Error opening web browser: {e}")
            logger.info(f"📊 Please manually open: {self.web_server_url}")
    
    def stop_web_server(self):
        """Stop the web dashboard server"""
        if self.web_server_process:
            logger.info("🛑 Stopping web dashboard server...")
            self.web_server_process.terminate()
            self.web_server_process.wait()
            logger.info("✅ Web dashboard server stopped")
    
    def create_enhanced_results_page(self, results: Dict[str, Any]):
        """Create an enhanced results page with pass/fail visualization"""
        
        # Create a custom results page
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        summary = results.get("results", {}).get("summary", {})
        
        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MeshRider MCP Foundation - Test Results</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css" rel="stylesheet">
    <style>
        .test-result-card {{
            transition: transform 0.2s;
            margin-bottom: 20px;
        }}
        .test-result-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        }}
        .status-pass {{
            background: linear-gradient(135deg, #28a745, #20c997);
            color: white;
        }}
        .status-fail {{
            background: linear-gradient(135deg, #dc3545, #fd7e14);
            color: white;
        }}
        .status-warning {{
            background: linear-gradient(135deg, #ffc107, #fd7e14);
            color: white;
        }}
        .progress-lg {{
            height: 30px;
            font-size: 1.1rem;
        }}
        .metric-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 15px;
        }}
        .ai-insight-card {{
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            color: white;
            border-radius: 15px;
        }}
        .pulse {{
            animation: pulse 2s infinite;
        }}
        @keyframes pulse {{
            0% {{ transform: scale(1); }}
            50% {{ transform: scale(1.05); }}
            100% {{ transform: scale(1); }}
        }}
    </style>
</head>
<body class="bg-light">
    <nav class="navbar navbar-expand-lg navbar-dark bg-primary">
        <div class="container">
            <a class="navbar-brand" href="#">
                <i class="fas fa-wifi me-2"></i>MeshRider MCP Foundation
            </a>
            <div class="navbar-nav ms-auto">
                <span class="navbar-text">
                    <i class="fas fa-clock me-2"></i>Test Run: {timestamp}
                </span>
            </div>
        </div>
    </nav>

    <div class="container mt-4">
        <!-- Header with Overall Status -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card test-result-card {self._get_status_class(summary.get('success_rate', 0))}">
                    <div class="card-body text-center">
                        <h1 class="card-title">
                            <i class="fas fa-{self._get_status_icon(summary.get('success_rate', 0))} me-3"></i>
                            Test Execution Complete
                        </h1>
                        <h2 class="card-subtitle mb-3">
                            Overall Status: {summary.get('overall_status', 'UNKNOWN')}
                        </h2>
                        <div class="progress progress-lg mx-auto" style="width: 60%;">
                            <div class="progress-bar bg-white" 
                                 style="width: {summary.get('success_rate', 0) * 100}%">
                                {summary.get('success_rate', 0):.1%} Success Rate
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Key Metrics -->
        <div class="row mb-4">
            <div class="col-md-3">
                <div class="card metric-card text-center">
                    <div class="card-body">
                        <i class="fas fa-microchip fa-3x mb-3"></i>
                        <h3>{len(results.get('devices', []))}</h3>
                        <p class="mb-0">Devices Tested</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card metric-card text-center">
                    <div class="card-body">
                        <i class="fas fa-tasks fa-3x mb-3"></i>
                        <h3>{summary.get('total_scenarios', 0)}</h3>
                        <p class="mb-0">Total Scenarios</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card metric-card text-center">
                    <div class="card-body">
                        <i class="fas fa-check-circle fa-3x mb-3"></i>
                        <h3>{summary.get('passed_scenarios', 0)}</h3>
                        <p class="mb-0">Passed</p>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card metric-card text-center">
                    <div class="card-body">
                        <i class="fas fa-times-circle fa-3x mb-3"></i>
                        <h3>{summary.get('failed_scenarios', 0)}</h3>
                        <p class="mb-0">Failed</p>
                    </div>
                </div>
            </div>
        </div>

        <!-- AI Insights -->
        <div class="row mb-4">
            <div class="col-12">
                <div class="card ai-insight-card">
                    <div class="card-body">
                        <h4 class="card-title">
                            <i class="fas fa-brain me-2"></i>AI-Generated Insights
                        </h4>
                        <div class="row">
                            <div class="col-md-6">
                                <h6>Performance Analysis:</h6>
                                <p>{self._get_ai_insight(results, 'performance_analysis')}</p>
                            </div>
                            <div class="col-md-6">
                                <h6>Recommendations:</h6>
                                <ul>
                                    {self._get_recommendations_html(results)}
                                </ul>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Detailed Results -->
        <div class="row">
            <div class="col-12">
                <h3><i class="fas fa-list-alt me-2"></i>Detailed Test Results</h3>
            </div>
        </div>

        <div class="row" id="detailed-results">
            {self._generate_detailed_results_html(results)}
        </div>

        <!-- Action Buttons -->
        <div class="row mt-4">
            <div class="col-12 text-center">
                <button class="btn btn-primary btn-lg me-3" onclick="runNewTest()">
                    <i class="fas fa-play me-2"></i>Run New Test
                </button>
                <button class="btn btn-success btn-lg me-3" onclick="downloadResults()">
                    <i class="fas fa-download me-2"></i>Download Results
                </button>
                <button class="btn btn-info btn-lg" onclick="refreshDashboard()">
                    <i class="fas fa-sync me-2"></i>Refresh Dashboard
                </button>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.3/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        function runNewTest() {{
            if (confirm('This will run a new test suite. Continue?')) {{
                window.location.href = '/';
            }}
        }}
        
        function downloadResults() {{
            const data = {json.dumps(results, indent=2)};
            const dataStr = JSON.stringify(data, null, 2);
            const dataBlob = new Blob([dataStr], {{type: 'application/json'}});
            const url = URL.createObjectURL(dataBlob);
            const link = document.createElement('a');
            link.href = url;
            link.download = 'meshrider_test_results_{timestamp}.json';
            link.click();
            URL.revokeObjectURL(url);
        }}
        
        function refreshDashboard() {{
            location.reload();
        }}
        
        // Auto-refresh every 30 seconds
        setInterval(refreshDashboard, 30000);
    </script>
</body>
</html>
        """
        
        # Save the enhanced results page
        with open("templates/enhanced_results.html", "w") as f:
            f.write(html_content)
        
        return html_content
    
    def _get_status_class(self, success_rate: float) -> str:
        """Get CSS class based on success rate"""
        if success_rate >= 0.8:
            return "status-pass"
        elif success_rate >= 0.6:
            return "status-warning"
        else:
            return "status-fail"
    
    def _get_status_icon(self, success_rate: float) -> str:
        """Get icon based on success rate"""
        if success_rate >= 0.8:
            return "check-circle"
        elif success_rate >= 0.6:
            return "exclamation-triangle"
        else:
            return "times-circle"
    
    def _get_ai_insight(self, results: Dict[str, Any], key: str) -> str:
        """Extract AI insight from results"""
        ai_insights = results.get("results", {}).get("ai_insights", {})
        if isinstance(ai_insights, dict):
            for model, insights in ai_insights.items():
                if isinstance(insights, dict) and key in insights:
                    return insights[key]
        return "AI insights not available"
    
    def _get_recommendations_html(self, results: Dict[str, Any]) -> str:
        """Generate HTML for recommendations"""
        ai_insights = results.get("results", {}).get("ai_insights", {})
        recommendations = []
        
        if isinstance(ai_insights, dict):
            for model, insights in ai_insights.items():
                if isinstance(insights, dict) and "recommendations" in insights:
                    recommendations.extend(insights["recommendations"])
        
        if not recommendations:
            recommendations = ["No specific recommendations available"]
        
        return "".join([f"<li>{rec}</li>" for rec in recommendations[:5]])
    
    def _generate_detailed_results_html(self, results: Dict[str, Any]) -> str:
        """Generate HTML for detailed results"""
        scenarios = results.get("results", {}).get("scenarios", [])
        html = ""
        
        for i, scenario in enumerate(scenarios):
            status = scenario.get("validation", {}).get("passed", False)
            status_class = "status-pass" if status else "status-fail"
            status_icon = "check-circle" if status else "times-circle"
            
            html += f"""
            <div class="col-md-6 col-lg-4 mb-3">
                <div class="card test-result-card {status_class}">
                    <div class="card-body">
                        <h6 class="card-title">
                            <i class="fas fa-{status_icon} me-2"></i>
                            Scenario {i+1}
                        </h6>
                        <p class="card-text">
                            <strong>Name:</strong> {scenario.get('scenario', {}).get('name', 'Unknown')}<br>
                            <strong>Status:</strong> {'PASS' if status else 'FAIL'}<br>
                            <strong>Confidence:</strong> {scenario.get('validation', {}).get('confidence', 0):.2f}
                        </p>
                    </div>
                </div>
            </div>
            """
        
        return html
    
    async def run_tests_with_webui(self):
        """Main method to run tests and open web UI"""
        try:
            # Step 1: Run the test suite
            logger.info("🚀 Starting test execution...")
            results = await self.run_complete_test_suite()
            self.test_results = results
            
            # Step 2: Create enhanced results page
            logger.info("📄 Creating enhanced results page...")
            self.create_enhanced_results_page(results)
            
            # Step 3: Start web server
            logger.info("🌐 Starting web dashboard...")
            if not self.start_web_server():
                logger.error("❌ Failed to start web server")
                return False
            
            # Step 4: Open web browser
            logger.info("🌐 Opening web browser...")
            self.open_web_browser()
            
            # Step 5: Keep server running
            logger.info("✅ Test execution complete! Web UI is now available.")
            logger.info(f"📊 Dashboard URL: {self.web_server_url}")
            logger.info("🔧 Press Ctrl+C to stop the web server")
            
            # Keep the server running
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                logger.info("\n🛑 Shutting down...")
                self.stop_web_server()
                logger.info("✅ Shutdown complete")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Error in test execution: {e}")
            self.stop_web_server()
            return False

def signal_handler(signum, frame):
    """Handle Ctrl+C gracefully"""
    logger.info("\n🛑 Received interrupt signal. Shutting down...")
    sys.exit(0)

async def main():
    """Main entry point"""
    # Set up signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    # Create and run the test runner
    runner = TestRunnerWithWebUI()
    success = await runner.run_tests_with_webui()
    
    if success:
        logger.info("✅ Test execution and web UI setup completed successfully!")
    else:
        logger.error("❌ Test execution or web UI setup failed!")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
