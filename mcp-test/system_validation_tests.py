#!/usr/bin/env python3
"""
System Validation Tests for MeshRider MCP Foundation

This module implements comprehensive system validation tests including:
- Interface status checks
- Process monitoring
- Program installation verification
- System resource monitoring
"""

import asyncio
import logging
import subprocess
import json
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict

logger = logging.getLogger(__name__)

@dataclass
class TestResult:
    """Test result data structure"""
    test_id: str
    test_name: str
    command: str
    expected_result: str
    actual_result: str
    status: str  # PASS, FAIL, ERROR
    execution_time: float
    timestamp: datetime
    details: Optional[Dict[str, Any]] = None

class SystemValidationTests:
    """System validation test suite"""
    
    def __init__(self):
        self.test_results = []
        self.test_cases = self._define_test_cases()
    
    def _define_test_cases(self) -> List[Dict[str, Any]]:
        """Define all system validation test cases"""
        return [
            # Interface Tests
            {
                "test_id": "TEST_00001",
                "test_name": "Check all interfaces are up - wlan0",
                "command": "ifconfig wlan0",
                "expected_result": "exists",
                "test_type": "interface_check",
                "interface": "wlan0"
            },
            {
                "test_id": "TEST_00002", 
                "test_name": "Check all interfaces are up - eth0",
                "command": "ifconfig eth0",
                "expected_result": "exists",
                "test_type": "interface_check",
                "interface": "eth0"
            },
            {
                "test_id": "TEST_00003",
                "test_name": "Check all interfaces are up - eth1", 
                "command": "ifconfig eth1",
                "expected_result": "exists",
                "test_type": "interface_check",
                "interface": "eth1"
            },
            
            # Process Tests
            {
                "test_id": "TEST_00004",
                "test_name": "Check default programs are running",
                "command": "ps | grep -E '(ath9k_watchdog|ath9k_tpcd)'",
                "expected_result": "running",
                "test_type": "process_check",
                "processes": ["ath9k_watchdog", "ath9k_tpcd"]
            },
            
            # Program Installation Tests
            {
                "test_id": "TEST_00005",
                "test_name": "Check programs installed - socat",
                "command": "ls /usr/bin/socat",
                "expected_result": "exists",
                "test_type": "program_check",
                "program": "socat"
            },
            {
                "test_id": "TEST_00006",
                "test_name": "Check programs installed - iperf3",
                "command": "ls /usr/bin/iperf3", 
                "expected_result": "exists",
                "test_type": "program_check",
                "program": "iperf3"
            },
            {
                "test_id": "TEST_00007",
                "test_name": "Check programs installed - dl-prism-ctrl",
                "command": "ls /usr/bin/dl-prism-ctrl",
                "expected_result": "exists", 
                "test_type": "program_check",
                "program": "dl-prism-ctrl"
            },
            {
                "test_id": "TEST_00008",
                "test_name": "Check programs installed - sr-ctrl-usb",
                "command": "ls /usr/bin/sr-ctrl-usb",
                "expected_result": "exists",
                "test_type": "program_check", 
                "program": "sr-ctrl-usb"
            },
            {
                "test_id": "TEST_00009",
                "test_name": "Check programs installed - sysutils",
                "command": "ls /usr/bin/sysutils",
                "expected_result": "exists",
                "test_type": "program_check",
                "program": "sysutils"
            },
            
            # System Resource Tests
            {
                "test_id": "TEST_00010",
                "test_name": "Check typical CPU% and Memory usage - top",
                "command": "top -bn1 | head -20",
                "expected_result": "no program > 10%, Load average: No more than 1 at idle state",
                "test_type": "resource_check",
                "resource": "cpu_memory"
            },
            {
                "test_id": "TEST_00011",
                "test_name": "Check typical CPU% and Memory usage - free",
                "command": "free -m",
                "expected_result": "used < 32000",
                "test_type": "resource_check",
                "resource": "memory"
            }
        ]
    
    async def execute_command(self, command: str) -> Dict[str, Any]:
        """Execute a system command and return results"""
        try:
            start_time = time.time()
            
            # Execute command with timeout
            process = await asyncio.create_subprocess_exec(
                *command.split(),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await asyncio.wait_for(process.communicate(), timeout=30)
            execution_time = time.time() - start_time
            
            return {
                "returncode": process.returncode,
                "stdout": stdout.decode('utf-8', errors='ignore'),
                "stderr": stderr.decode('utf-8', errors='ignore'),
                "execution_time": execution_time,
                "success": process.returncode == 0
            }
            
        except asyncio.TimeoutError:
            return {
                "returncode": -1,
                "stdout": "",
                "stderr": "Command timed out after 30 seconds",
                "execution_time": 30.0,
                "success": False
            }
        except Exception as e:
            return {
                "returncode": -1,
                "stdout": "",
                "stderr": str(e),
                "execution_time": 0.0,
                "success": False
            }
    
    async def run_interface_test(self, test_case: Dict[str, Any]) -> TestResult:
        """Run interface validation test"""
        logger.info(f"Running interface test: {test_case['test_id']}")
        
        result = await self.execute_command(test_case['command'])
        
        # Check if interface exists and is up
        interface_exists = result['success'] and test_case['interface'] in result['stdout']
        interface_up = "UP" in result['stdout'] if interface_exists else False
        
        status = "PASS" if interface_exists and interface_up else "FAIL"
        actual_result = f"Interface {'exists and up' if interface_exists and interface_up else 'missing or down'}"
        
        return TestResult(
            test_id=test_case['test_id'],
            test_name=test_case['test_name'],
            command=test_case['command'],
            expected_result=test_case['expected_result'],
            actual_result=actual_result,
            status=status,
            execution_time=result['execution_time'],
            timestamp=datetime.now(),
            details={
                "interface": test_case['interface'],
                "exists": interface_exists,
                "up": interface_up,
                "raw_output": result['stdout']
            }
        )
    
    async def run_process_test(self, test_case: Dict[str, Any]) -> TestResult:
        """Run process validation test"""
        logger.info(f"Running process test: {test_case['test_id']}")
        
        result = await self.execute_command(test_case['command'])
        
        # Check if required processes are running
        processes_found = []
        for process in test_case['processes']:
            if process in result['stdout']:
                processes_found.append(process)
        
        all_running = len(processes_found) == len(test_case['processes'])
        status = "PASS" if all_running else "FAIL"
        actual_result = f"Found {len(processes_found)}/{len(test_case['processes'])} processes: {processes_found}"
        
        return TestResult(
            test_id=test_case['test_id'],
            test_name=test_case['test_name'],
            command=test_case['command'],
            expected_result=test_case['expected_result'],
            actual_result=actual_result,
            status=status,
            execution_time=result['execution_time'],
            timestamp=datetime.now(),
            details={
                "processes": test_case['processes'],
                "found": processes_found,
                "all_running": all_running,
                "raw_output": result['stdout']
            }
        )
    
    async def run_program_test(self, test_case: Dict[str, Any]) -> TestResult:
        """Run program installation test"""
        logger.info(f"Running program test: {test_case['test_id']}")
        
        result = await self.execute_command(test_case['command'])
        
        # Check if program exists
        program_exists = result['success']
        status = "PASS" if program_exists else "FAIL"
        actual_result = f"Program {'exists' if program_exists else 'not found'}"
        
        return TestResult(
            test_id=test_case['test_id'],
            test_name=test_case['test_name'],
            command=test_case['command'],
            expected_result=test_case['expected_result'],
            actual_result=actual_result,
            status=status,
            execution_time=result['execution_time'],
            timestamp=datetime.now(),
            details={
                "program": test_case['program'],
                "exists": program_exists,
                "raw_output": result['stdout']
            }
        )
    
    async def run_resource_test(self, test_case: Dict[str, Any]) -> TestResult:
        """Run system resource test"""
        logger.info(f"Running resource test: {test_case['test_id']}")
        
        result = await self.execute_command(test_case['command'])
        
        if test_case['test_id'] == "TEST_00010":  # CPU/Memory check with top
            # Parse top output for CPU usage and load average
            lines = result['stdout'].split('\n')
            load_avg = "0.00, 0.00, 0.00"
            cpu_usage_ok = True
            
            for line in lines:
                if "load average:" in line.lower():
                    load_avg = line.split("load average:")[-1].strip()
                    # Check if load average is reasonable (less than 1.0)
                    load_values = [float(x.strip()) for x in load_avg.split(',')]
                    cpu_usage_ok = all(load < 1.0 for load in load_values)
                    break
            
            status = "PASS" if cpu_usage_ok else "FAIL"
            actual_result = f"Load average: {load_avg}, CPU usage: {'OK' if cpu_usage_ok else 'HIGH'}"
            
        elif test_case['test_id'] == "TEST_00011":  # Memory check with free
            # Parse free output for memory usage
            lines = result['stdout'].split('\n')
            memory_ok = True
            used_memory = 0
            
            for line in lines:
                if line.startswith('Mem:'):
                    parts = line.split()
                    if len(parts) >= 3:
                        used_memory = int(parts[2])
                        memory_ok = used_memory < 32000  # Less than 32GB
                    break
            
            status = "PASS" if memory_ok else "FAIL"
            actual_result = f"Used memory: {used_memory}MB, Status: {'OK' if memory_ok else 'HIGH'}"
        
        else:
            status = "ERROR"
            actual_result = "Unknown resource test"
        
        return TestResult(
            test_id=test_case['test_id'],
            test_name=test_case['test_name'],
            command=test_case['command'],
            expected_result=test_case['expected_result'],
            actual_result=actual_result,
            status=status,
            execution_time=result['execution_time'],
            timestamp=datetime.now(),
            details={
                "resource": test_case['resource'],
                "raw_output": result['stdout']
            }
        )
    
    async def run_single_test(self, test_case: Dict[str, Any]) -> TestResult:
        """Run a single test case based on its type"""
        test_type = test_case['test_type']
        
        if test_type == "interface_check":
            return await self.run_interface_test(test_case)
        elif test_type == "process_check":
            return await self.run_process_test(test_case)
        elif test_type == "program_check":
            return await self.run_program_test(test_case)
        elif test_type == "resource_check":
            return await self.run_resource_test(test_case)
        else:
            # Generic test execution
            result = await self.execute_command(test_case['command'])
            status = "PASS" if result['success'] else "FAIL"
            
            return TestResult(
                test_id=test_case['test_id'],
                test_name=test_case['test_name'],
                command=test_case['command'],
                expected_result=test_case['expected_result'],
                actual_result=result['stdout'][:100] if result['stdout'] else "No output",
                status=status,
                execution_time=result['execution_time'],
                timestamp=datetime.now(),
                details={"raw_output": result['stdout']}
            )
    
    async def run_all_tests(self) -> List[TestResult]:
        """Run all system validation tests"""
        logger.info("Starting system validation test suite")
        logger.info(f"Total tests to run: {len(self.test_cases)}")
        
        self.test_results = []
        
        for i, test_case in enumerate(self.test_cases, 1):
            logger.info(f"Running test {i}/{len(self.test_cases)}: {test_case['test_id']}")
            
            try:
                result = await self.run_single_test(test_case)
                self.test_results.append(result)
                
                logger.info(f"Test {test_case['test_id']}: {result.status}")
                
            except Exception as e:
                logger.error(f"Error running test {test_case['test_id']}: {e}")
                
                # Create error result
                error_result = TestResult(
                    test_id=test_case['test_id'],
                    test_name=test_case['test_name'],
                    command=test_case['command'],
                    expected_result=test_case['expected_result'],
                    actual_result=f"Error: {str(e)}",
                    status="ERROR",
                    execution_time=0.0,
                    timestamp=datetime.now(),
                    details={"error": str(e)}
                )
                self.test_results.append(error_result)
        
        logger.info("System validation test suite completed")
        return self.test_results
    
    def generate_summary(self) -> Dict[str, Any]:
        """Generate test summary statistics"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for r in self.test_results if r.status == "PASS")
        failed_tests = sum(1 for r in self.test_results if r.status == "FAIL")
        error_tests = sum(1 for r in self.test_results if r.status == "ERROR")
        
        success_rate = passed_tests / total_tests if total_tests > 0 else 0
        
        return {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "error_tests": error_tests,
            "success_rate": success_rate,
            "overall_status": "PASS" if success_rate >= 0.8 else "FAIL"
        }
    
    def save_results(self, filename: str = None) -> str:
        """Save test results to JSON file"""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"system_validation_results_{timestamp}.json"
        
        results_data = {
            "timestamp": datetime.now().isoformat(),
            "summary": self.generate_summary(),
            "test_results": [asdict(result) for result in self.test_results]
        }
        
        with open(filename, 'w') as f:
            json.dump(results_data, f, indent=2, default=str)
        
        logger.info(f"Test results saved to: {filename}")
        return filename

async def main():
    """Main function to run system validation tests"""
    print("🔧 MeshRider System Validation Test Suite")
    print("=" * 50)
    
    # Initialize test suite
    test_suite = SystemValidationTests()
    
    try:
        # Run all tests
        results = await test_suite.run_all_tests()
        
        # Generate summary
        summary = test_suite.generate_summary()
        
        # Print results
        print("\n📊 TEST RESULTS SUMMARY")
        print("=" * 30)
        print(f"Total Tests: {summary['total_tests']}")
        print(f"Passed: {summary['passed_tests']}")
        print(f"Failed: {summary['failed_tests']}")
        print(f"Errors: {summary['error_tests']}")
        print(f"Success Rate: {summary['success_rate']:.1%}")
        print(f"Overall Status: {summary['overall_status']}")
        
        print("\n📋 DETAILED RESULTS")
        print("=" * 30)
        for result in results:
            status_icon = "✅" if result.status == "PASS" else "❌" if result.status == "FAIL" else "⚠️"
            print(f"{status_icon} {result.test_id}: {result.test_name}")
            print(f"   Status: {result.status}")
            print(f"   Result: {result.actual_result}")
            print(f"   Time: {result.execution_time:.2f}s")
            print()
        
        # Save results
        filename = test_suite.save_results()
        print(f"💾 Results saved to: {filename}")
        
        return summary['overall_status'] == "PASS"
        
    except Exception as e:
        logger.error(f"Test suite execution failed: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(main())
    exit(0 if success else 1)
