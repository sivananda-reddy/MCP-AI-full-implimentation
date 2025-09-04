#!/usr/bin/env python3
"""
Enhanced MeshRider MCP Foundation Test Runner

This script runs both the MCP Foundation tests and the system validation tests,
providing a comprehensive test suite with web UI integration.
"""

import asyncio
import logging
import json
import subprocess
import webbrowser
import time
import sys
import os
from datetime import datetime
from typing import Dict, Any, List

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from meshrider_mcp.core.orchestrator import (
    ClaudeCodeMCPOrchestrator,
    TestConfiguration,
    OrchestrationMode
)

from system_validation_tests import SystemValidationTests

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('enhanced_mcp_test_run.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class EnhancedMCPTestRunner:
    """Enhanced test runner that combines MCP Foundation and system validation tests"""
    
    def __init__(self):
        self.mcp_results = None
        self.system_results = None
        self.combined_results = None
        self.web_server_process = None
        self.web_server_port = 5000
        self.web_server_url = f"http://localhost:{self.web_server_port}"
    
    async def run_mcp_foundation_tests(self) -> Dict[str, Any]:
        """Run the MCP Foundation test suite"""
        logger.info("🚀 Running MeshRider MCP Foundation Tests")
        logger.info("=" * 50)
        
        try:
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
            
            # Run the complete test suite
            results = await orchestrator.run_complete_test_suite()
            
            logger.info("✅ MCP Foundation tests completed successfully!")
            return results
            
        except Exception as e:
            logger.error(f"❌ MCP Foundation tests failed: {e}")
            return {
                "error": str(e),
                "status": "failed",
                "timestamp": datetime.now().isoformat()
            }
    
    async def run_system_validation_tests(self) -> Dict[str, Any]:
        """Run the system validation test suite"""
        logger.info("🔧 Running System Validation Tests")
        logger.info("=" * 50)
        
        try:
            # Initialize and run system validation tests
            test_suite = SystemValidationTests()
            test_results = await test_suite.run_all_tests()
            
            # Generate summary
            summary = test_suite.generate_summary()
            
            # Create results structure
            results = {
                "timestamp": datetime.now().isoformat(),
                "summary": summary,
                "test_results": [
                    {
                        "test_id": result.test_id,
                        "test_name": result.test_name,
                        "command": result.command,
                        "expected_result": result.expected_result,
                        "actual_result": result.actual_result,
                        "status": result.status,
                        "execution_time": result.execution_time,
                        "timestamp": result.timestamp.isoformat(),
                        "details": result.details
                    }
                    for result in test_results
                ]
            }
            
            logger.info("✅ System validation tests completed successfully!")
            return results
            
        except Exception as e:
            logger.error(f"❌ System validation tests failed: {e}")
            return {
                "error": str(e),
                "status": "failed",
                "timestamp": datetime.now().isoformat()
            }
    
    def combine_results(self, mcp_results: Dict[str, Any], system_results: Dict[str, Any]) -> Dict[str, Any]:
        """Combine MCP Foundation and system validation results"""
        logger.info("📊 Combining test results...")
        
        # Calculate combined statistics
        mcp_summary = mcp_results.get("results", {}).get("summary", {})
        system_summary = system_results.get("summary", {})
        
        total_tests = mcp_summary.get("total_scenarios", 0) + system_summary.get("total_tests", 0)
        passed_tests = mcp_summary.get("passed_scenarios", 0) + system_summary.get("passed_tests", 0)
        failed_tests = mcp_summary.get("failed_scenarios", 0) + system_summary.get("failed_tests", 0)
        
        success_rate = passed_tests / total_tests if total_tests > 0 else 0
        
        combined_results = {
            "timestamp": datetime.now().isoformat(),
            "test_suite": "Enhanced MeshRider MCP Foundation + System Validation",
            "summary": {
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "success_rate": success_rate,
                "overall_status": "PASS" if success_rate >= 0.8 else "FAIL"
            },
            "mcp_foundation": {
                "summary": mcp_summary,
                "results": mcp_results
            },
            "system_validation": {
                "summary": system_summary,
                "results": system_results
            },
            "ai_insights": mcp_results.get("results", {}).get("ai_insights", {}),
            "recommendations": self._generate_combined_recommendations(mcp_results, system_results)
        }
        
        return combined_results
    
    def _generate_combined_recommendations(self, mcp_results: Dict[str, Any], system_results: Dict[str, Any]) -> List[str]:
        """Generate combined recommendations from both test suites"""
        recommendations = []
        
        # MCP Foundation recommendations
        mcp_insights = mcp_results.get("results", {}).get("ai_insights", {})
        if isinstance(mcp_insights, dict):
            for model, insights in mcp_insights.items():
                if isinstance(insights, dict) and "recommendations" in insights:
                    recommendations.extend(insights["recommendations"])
        
        # System validation recommendations
        system_summary = system_results.get("summary", {})
        if system_summary.get("success_rate", 0) < 0.8:
            recommendations.append("System validation tests show issues that need attention")
        
        failed_tests = system_summary.get("failed_tests", 0)
        if failed_tests > 0:
            recommendations.append(f"Address {failed_tests} failed system validation tests")
        
        # Add specific recommendations based on failed tests
        test_results = system_results.get("test_results", [])
        for result in test_results:
            if result.get("status") == "FAIL":
                if "interface" in result.get("test_name", "").lower():
                    recommendations.append("Check network interface configuration")
                elif "process" in result.get("test_name", "").lower():
                    recommendations.append("Verify required processes are running")
                elif "program" in result.get("test_name", "").lower():
                    recommendations.append("Install missing system programs")
                elif "resource" in result.get("test_name", "").lower():
                    recommendations.append("Monitor system resource usage")
        
        # Remove duplicates and limit to top recommendations
        unique_recommendations = list(set(recommendations))
        return unique_recommendations[:10]
    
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
    
    def save_combined_results(self, results: Dict[str, Any]) -> str:
        """Save combined results to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"enhanced_mcp_test_results_{timestamp}.json"
        
        with open(filename, "w") as f:
            json.dump(results, f, indent=2, default=str)
        
        logger.info(f"💾 Combined results saved to: {filename}")
        return filename
    
    async def run_complete_test_suite(self):
        """Run the complete enhanced test suite"""
        logger.info("🚀 Starting Enhanced MeshRider MCP Foundation Test Suite")
        logger.info("=" * 70)
        
        try:
            # Step 1: Run MCP Foundation tests
            logger.info("Step 1: Running MCP Foundation Tests")
            self.mcp_results = await self.run_mcp_foundation_tests()
            
            # Step 2: Run System Validation tests
            logger.info("Step 2: Running System Validation Tests")
            self.system_results = await self.run_system_validation_tests()
            
            # Step 3: Combine results
            logger.info("Step 3: Combining Test Results")
            self.combined_results = self.combine_results(self.mcp_results, self.system_results)
            
            # Step 4: Save results
            logger.info("Step 4: Saving Results")
            filename = self.save_combined_results(self.combined_results)
            
            # Step 5: Print summary
            self.print_summary()
            
            # Step 6: Start web server
            logger.info("Step 5: Starting Web Dashboard")
            if not self.start_web_server():
                logger.error("❌ Failed to start web server")
                return False
            
            # Step 7: Open web browser
            logger.info("Step 6: Opening Web Browser")
            self.open_web_browser()
            
            # Step 8: Keep server running
            logger.info("✅ Enhanced test suite completed! Web UI is now available.")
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
            logger.error(f"❌ Error in enhanced test execution: {e}")
            self.stop_web_server()
            return False
    
    def print_summary(self):
        """Print comprehensive test summary"""
        if not self.combined_results:
            return
        
        summary = self.combined_results["summary"]
        
        print("\n" + "=" * 70)
        print("📊 ENHANCED MCP FOUNDATION TEST SUITE - FINAL SUMMARY")
        print("=" * 70)
        
        print(f"🎯 Overall Status: {summary['overall_status']}")
        print(f"📈 Success Rate: {summary['success_rate']:.1%}")
        print(f"📊 Total Tests: {summary['total_tests']}")
        print(f"✅ Passed: {summary['passed_tests']}")
        print(f"❌ Failed: {summary['failed_tests']}")
        
        print("\n🔧 MCP Foundation Tests:")
        mcp_summary = self.combined_results["mcp_foundation"]["summary"]
        print(f"   📱 Devices: {mcp_summary.get('total_devices', 0)}")
        print(f"   🎯 Scenarios: {mcp_summary.get('total_scenarios', 0)}")
        print(f"   ✅ Passed: {mcp_summary.get('passed_scenarios', 0)}")
        print(f"   ❌ Failed: {mcp_summary.get('failed_scenarios', 0)}")
        
        print("\n🔧 System Validation Tests:")
        system_summary = self.combined_results["system_validation"]["summary"]
        print(f"   📊 Total Tests: {system_summary.get('total_tests', 0)}")
        print(f"   ✅ Passed: {system_summary.get('passed_tests', 0)}")
        print(f"   ❌ Failed: {system_summary.get('failed_tests', 0)}")
        print(f"   ⚠️  Errors: {system_summary.get('error_tests', 0)}")
        
        print("\n💡 Key Recommendations:")
        for i, rec in enumerate(self.combined_results["recommendations"][:5], 1):
            print(f"   {i}. {rec}")
        
        print("=" * 70)

async def main():
    """Main function"""
    print("🚀 Enhanced MeshRider MCP Foundation Test Runner")
    print("=" * 60)
    print("This will run both MCP Foundation and System Validation tests")
    print("and automatically open a web UI with comprehensive results.")
    print("=" * 60)
    
    # Create and run the enhanced test runner
    runner = EnhancedMCPTestRunner()
    success = await runner.run_complete_test_suite()
    
    if success:
        logger.info("✅ Enhanced test suite execution completed successfully!")
    else:
        logger.error("❌ Enhanced test suite execution failed!")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
