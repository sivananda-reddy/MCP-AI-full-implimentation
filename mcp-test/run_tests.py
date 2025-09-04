#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Runner for MeshRider Automation Testing Solution

This script runs all tests for the MeshRider MCP Foundation including:
- Unit tests
- Integration tests
- Performance tests
- Demo execution
- Configuration validation
"""

import sys
import os
import subprocess
import time
import json
from datetime import datetime
from pathlib import Path

def run_command(command, description):
    """Run a command and return success status"""
    print(f"\n🔧 {description}")
    print(f"   Command: {command}")
    print("-" * 50)
    
    try:
        result = subprocess.run(
            command, 
            shell=True, 
            capture_output=True, 
            text=True, 
            timeout=300
        )
        
        if result.returncode == 0:
            print("✅ Success")
            if result.stdout:
                print("   Output:")
                for line in result.stdout.strip().split('\n'):
                    if line.strip():
                        print(f"   {line}")
        else:
            print("❌ Failed")
            if result.stderr:
                print("   Error:")
                for line in result.stderr.strip().split('\n'):
                    if line.strip():
                        print(f"   {line}")
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ Timeout")
        return False
    except Exception as e:
        print(f"❌ Exception: {e}")
        return False
    
    return True

def check_dependencies():
    """Check if required dependencies are installed"""
    print("🔍 Checking Dependencies")
    print("=" * 50)
    
    required_packages = [
        "selenium",
        "requests", 
        "asyncio",
        "pytest",
        "numpy",
        "pandas"
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} - Missing")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
        print("   Install with: pip install -r requirements.txt")
        return False
    
    return True

def run_unit_tests():
    """Run unit tests"""
    print("\n🧪 Running Unit Tests")
    print("=" * 50)
    
    # Run the test suite
    success = run_command(
        "python test_meshrider.py",
        "Running MeshRider test suite"
    )
    
    return success

def run_configuration_tests():
    """Run configuration validation tests"""
    print("\n⚙️  Running Configuration Tests")
    print("=" * 50)
    
    success = run_command(
        "python meshrider_config.py",
        "Validating MeshRider configuration"
    )
    
    return success

def run_demo():
    """Run the demo script"""
    print("\n🎭 Running Demo")
    print("=" * 50)
    
    success = run_command(
        "python demo.py",
        "Running MeshRider MCP Foundation demo"
    )
    
    return success

def run_automation_engine():
    """Run the automation engine"""
    print("\n🤖 Running Automation Engine")
    print("=" * 50)
    
    success = run_command(
        "python meshrider_automation.py",
        "Running MeshRider automation engine"
    )
    
    return success

def check_output_files():
    """Check if output files were generated"""
    print("\n📁 Checking Output Files")
    print("=" * 50)
    
    expected_files = [
        "demo_results.json",
        "meshrider_automation_report.json"
    ]
    
    all_exist = True
    
    for filename in expected_files:
        if os.path.exists(filename):
            print(f"✅ {filename}")
            
            # Show file size
            size = os.path.getsize(filename)
            print(f"   Size: {size} bytes")
            
            # Show first few lines for JSON files
            if filename.endswith('.json'):
                try:
                    with open(filename, 'r') as f:
                        data = json.load(f)
                        print(f"   Type: JSON with {len(data)} top-level keys")
                except:
                    print(f"   Type: JSON (parse error)")
        else:
            print(f"❌ {filename} - Missing")
            all_exist = False
    
    return all_exist

def run_performance_benchmark():
    """Run performance benchmark"""
    print("\n⚡ Running Performance Benchmark")
    print("=" * 50)
    
    start_time = time.time()
    
    # Run a quick performance test
    success = run_command(
        "python -c \"import time; import asyncio; from meshrider_automation import MeshRiderAutomationEngine; async def test(): engine = MeshRiderAutomationEngine(); await engine.run_full_automation(); asyncio.run(test())\"",
        "Running performance benchmark"
    )
    
    end_time = time.time()
    execution_time = end_time - start_time
    
    print(f"\n⏱️  Total execution time: {execution_time:.2f} seconds")
    
    if execution_time < 30:
        print("✅ Performance: Good")
    elif execution_time < 60:
        print("⚠️  Performance: Acceptable")
    else:
        print("❌ Performance: Slow")
    
    return success

def generate_test_report(results):
    """Generate a test report"""
    print("\n📊 Test Report")
    print("=" * 50)
    
    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result)
    failed_tests = total_tests - passed_tests
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {failed_tests}")
    print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
    
    if failed_tests > 0:
        print("\nFailed Tests:")
        for test_name, result in results.items():
            if not result:
                print(f"  ❌ {test_name}")
    
    # Save report to file
    report_data = {
        "timestamp": datetime.now().isoformat(),
        "summary": {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "success_rate": passed_tests/total_tests if total_tests > 0 else 0
        },
        "results": results
    }
    
    with open("test_report.json", "w") as f:
        json.dump(report_data, f, indent=2)
    
    print(f"\n📄 Test report saved to: test_report.json")
    
    return passed_tests == total_tests

def main():
    """Main test runner function"""
    print("🚀 MeshRider Test Runner")
    print("=" * 50)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Store test results
    test_results = {}
    
    # Check dependencies
    test_results["dependencies"] = check_dependencies()
    
    if not test_results["dependencies"]:
        print("\n❌ Dependencies check failed. Please install missing packages.")
        return 1
    
    # Run configuration tests
    test_results["configuration"] = run_configuration_tests()
    
    # Run unit tests
    test_results["unit_tests"] = run_unit_tests()
    
    # Run demo
    test_results["demo"] = run_demo()
    
    # Run automation engine
    test_results["automation_engine"] = run_automation_engine()
    
    # Check output files
    test_results["output_files"] = check_output_files()
    
    # Run performance benchmark
    test_results["performance"] = run_performance_benchmark()
    
    # Generate final report
    overall_success = generate_test_report(test_results)
    
    print("\n" + "=" * 50)
    if overall_success:
        print("🎉 All tests passed successfully!")
        print("✅ MeshRider Automation Testing Solution is ready to use")
    else:
        print("❌ Some tests failed. Please check the report above.")
        print("🔧 Review failed tests and fix issues before proceeding")
    
    print(f"Completed at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    return 0 if overall_success else 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
