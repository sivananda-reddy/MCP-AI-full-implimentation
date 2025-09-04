#!/usr/bin/env python3
"""
Enhanced Jenkins Pipeline Runner
Combines MCP Foundation, System Validation, and Integrated Functional Tests
"""

import asyncio
import json
import logging
import os
import subprocess
import time
from datetime import datetime
from typing import Dict, List, Any

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EnhancedJenkinsPipeline:
    """Enhanced Jenkins pipeline that runs all test suites"""
    
    def __init__(self):
        self.results = {}
        self.start_time = datetime.now()
        
    async def run_complete_pipeline(self) -> Dict[str, Any]:
        """Run the complete enhanced pipeline"""
        logger.info("🚀 Starting Enhanced Jenkins Pipeline")
        logger.info("=" * 60)
        
        pipeline_stages = [
            ("Environment Setup", self._setup_environment),
            ("MCP Foundation Tests", self._run_mcp_foundation_tests),
            ("System Validation Tests", self._run_system_validation_tests),
            ("Integrated Functional Tests", self._run_integrated_functional_tests),
            ("Test Reporting", self._generate_comprehensive_report),
            ("Web UI Launch", self._launch_web_ui)
        ]
        
        for stage_name, stage_function in pipeline_stages:
            logger.info(f"📋 Executing Stage: {stage_name}")
            try:
                stage_result = await stage_function()
                self.results[stage_name.lower().replace(" ", "_")] = stage_result
                logger.info(f"✅ {stage_name} completed successfully")
            except Exception as e:
                logger.error(f"❌ {stage_name} failed: {e}")
                self.results[stage_name.lower().replace(" ", "_")] = {
                    "status": "FAILED",
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                }
        
        return self.results
    
    async def _setup_environment(self) -> Dict[str, Any]:
        """Setup test environment"""
        logger.info("🔧 Setting up test environment...")
        
        # Create necessary directories
        directories = ["test_results", "reports", "logs", "Configs"]
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
        
        # Check Python version
        python_version = subprocess.check_output(["python3", "--version"]).decode().strip()
        
        # Install requirements if needed
        try:
            subprocess.run(["pip3", "install", "-r", "requirements.txt"], 
                         check=True, capture_output=True)
        except subprocess.CalledProcessError:
            logger.warning("Could not install requirements.txt, continuing...")
        
        return {
            "status": "SUCCESS",
            "python_version": python_version,
            "directories_created": directories,
            "timestamp": datetime.now().isoformat()
        }
    
    async def _run_mcp_foundation_tests(self) -> Dict[str, Any]:
        """Run MCP Foundation tests"""
        logger.info("🤖 Running MCP Foundation Tests...")
        
        try:
            # Run MCP Foundation tests
            result = subprocess.run(
                ["python3", "meshrider_mcp/main.py", "--demo"],
                capture_output=True,
                text=True,
                timeout=300  # 5 minute timeout
            )
            
            return {
                "status": "SUCCESS" if result.returncode == 0 else "FAILED",
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "timestamp": datetime.now().isoformat()
            }
            
        except subprocess.TimeoutExpired:
            return {
                "status": "TIMEOUT",
                "error": "MCP Foundation tests timed out after 5 minutes",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "ERROR",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _run_system_validation_tests(self) -> Dict[str, Any]:
        """Run system validation tests"""
        logger.info("🔧 Running System Validation Tests...")
        
        try:
            # Run system validation tests
            result = subprocess.run(
                ["python3", "system_validation_tests.py"],
                capture_output=True,
                text=True,
                timeout=180  # 3 minute timeout
            )
            
            return {
                "status": "SUCCESS" if result.returncode == 0 else "FAILED",
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "timestamp": datetime.now().isoformat()
            }
            
        except subprocess.TimeoutExpired:
            return {
                "status": "TIMEOUT",
                "error": "System validation tests timed out after 3 minutes",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "ERROR",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _run_integrated_functional_tests(self) -> Dict[str, Any]:
        """Run integrated functional tests"""
        logger.info("🔗 Running Integrated Functional Tests...")
        
        try:
            # Run integrated functional tests
            result = subprocess.run(
                ["python3", "integrated_functional_tests.py"],
                capture_output=True,
                text=True,
                timeout=600  # 10 minute timeout
            )
            
            return {
                "status": "SUCCESS" if result.returncode == 0 else "FAILED",
                "returncode": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "timestamp": datetime.now().isoformat()
            }
            
        except subprocess.TimeoutExpired:
            return {
                "status": "TIMEOUT",
                "error": "Integrated functional tests timed out after 10 minutes",
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "status": "ERROR",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _generate_comprehensive_report(self) -> Dict[str, Any]:
        """Generate comprehensive test report"""
        logger.info("📊 Generating comprehensive test report...")
        
        # Collect all result files
        result_files = []
        for file in os.listdir("."):
            if file.endswith("_results.json") or file.endswith("_test_results.json"):
                result_files.append(file)
        
        # Generate combined report
        combined_report = {
            "pipeline_summary": {
                "start_time": self.start_time.isoformat(),
                "end_time": datetime.now().isoformat(),
                "duration_minutes": (datetime.now() - self.start_time).total_seconds() / 60,
                "stages_completed": len([r for r in self.results.values() if r.get("status") == "SUCCESS"]),
                "stages_failed": len([r for r in self.results.values() if r.get("status") in ["FAILED", "ERROR", "TIMEOUT"]]),
                "overall_status": "SUCCESS" if all(r.get("status") == "SUCCESS" for r in self.results.values()) else "FAILED"
            },
            "stage_results": self.results,
            "result_files": result_files,
            "timestamp": datetime.now().isoformat()
        }
        
        # Save combined report
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = f"enhanced_pipeline_report_{timestamp}.json"
        
        with open(report_file, 'w') as f:
            json.dump(combined_report, f, indent=2)
        
        logger.info(f"📄 Comprehensive report saved to: {report_file}")
        
        return {
            "status": "SUCCESS",
            "report_file": report_file,
            "combined_report": combined_report,
            "timestamp": datetime.now().isoformat()
        }
    
    async def _launch_web_ui(self) -> Dict[str, Any]:
        """Launch web UI for results"""
        logger.info("🌐 Launching Web UI...")
        
        try:
            # Start web dashboard in background
            subprocess.Popen(["python3", "web_dashboard.py"])
            
            # Wait a moment for server to start
            await asyncio.sleep(3)
            
            # Open browser
            import webbrowser
            webbrowser.open("http://localhost:5000")
            
            return {
                "status": "SUCCESS",
                "web_url": "http://localhost:5000",
                "message": "Web UI launched successfully",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "status": "ERROR",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def print_pipeline_summary(self):
        """Print pipeline execution summary"""
        print("\n" + "=" * 60)
        print("📊 ENHANCED JENKINS PIPELINE - EXECUTION SUMMARY")
        print("=" * 60)
        
        total_stages = len(self.results)
        successful_stages = len([r for r in self.results.values() if r.get("status") == "SUCCESS"])
        failed_stages = total_stages - successful_stages
        
        print(f"🎯 Overall Status: {'SUCCESS' if failed_stages == 0 else 'FAILED'}")
        print(f"📈 Success Rate: {(successful_stages/total_stages*100):.1f}%")
        print(f"📊 Total Stages: {total_stages}")
        print(f"✅ Successful: {successful_stages}")
        print(f"❌ Failed: {failed_stages}")
        
        print(f"\n⏱️  Execution Time: {(datetime.now() - self.start_time).total_seconds():.1f} seconds")
        
        print(f"\n📋 Stage Results:")
        for stage_name, result in self.results.items():
            status_icon = "✅" if result.get("status") == "SUCCESS" else "❌"
            print(f"  {status_icon} {stage_name.replace('_', ' ').title()}: {result.get('status', 'UNKNOWN')}")
        
        print(f"\n🌐 Web Dashboard: http://localhost:5000")
        print("=" * 60)

async def main():
    """Main function to run enhanced Jenkins pipeline"""
    pipeline = EnhancedJenkinsPipeline()
    
    try:
        # Run complete pipeline
        results = await pipeline.run_complete_pipeline()
        
        # Print summary
        pipeline.print_pipeline_summary()
        
        return results
        
    except KeyboardInterrupt:
        logger.info("🛑 Pipeline interrupted by user")
        return {"status": "INTERRUPTED"}
    except Exception as e:
        logger.error(f"❌ Pipeline failed with error: {e}")
        return {"status": "ERROR", "error": str(e)}

if __name__ == "__main__":
    asyncio.run(main())
