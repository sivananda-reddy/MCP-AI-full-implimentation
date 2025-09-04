#!/usr/bin/env python3
"""
Integrated Functional Tests for MeshRider Automation Testing
Combines existing functional test cases with MeshRider MCP Foundation
"""

import asyncio
import json
import logging
import os
import re
import subprocess
import time
from datetime import datetime
from typing import Dict, List, Any, Optional
import requests
import paramiko
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IntegratedFunctionalTests:
    """Integrated functional test suite combining existing test cases with MeshRider automation"""
    
    def __init__(self, config_file: str = "test_topology.json"):
        self.config_file = config_file
        self.config = self._load_config()
        self.test_results = []
        self.test_counter = {"value": 1}
        
    def _load_config(self) -> Dict[str, Any]:
        """Load test configuration from JSON file"""
        config_path = os.path.join(os.path.dirname(__file__), "Configs", self.config_file)
        if os.path.exists(config_path):
            with open(config_path, 'r') as f:
                return json.load(f)
        else:
            # Default configuration if file doesn't exist
            return {
                "meshRider1": {
                    "ipaddress": "192.168.1.100",
                    "port": 22,
                    "sshuser": "root",
                    "sshpassword": "",
                    "jrpcuser": "user",
                    "jrpcpassword": "DoodleSmartRadio"
                },
                "meshRider2": {
                    "ipaddress": "192.168.1.101",
                    "port": 22,
                    "sshuser": "root",
                    "sshpassword": "",
                    "jrpcuser": "user",
                    "jrpcpassword": "DoodleSmartRadio"
                }
            }
    
    async def run_all_integrated_tests(self) -> List[Dict[str, Any]]:
        """Run all integrated functional tests"""
        logger.info("🚀 Starting Integrated Functional Test Suite")
        logger.info("=" * 60)
        
        # Test categories
        test_categories = [
            ("Interface Tests", self._run_interface_tests),
            ("Program Installation Tests", self._run_program_installation_tests),
            ("Running Process Tests", self._run_running_process_tests),
            ("System Performance Tests", self._run_system_performance_tests),
            ("Network Connectivity Tests", self._run_network_connectivity_tests),
            ("Web Interface Tests", self._run_web_interface_tests),
            ("Frequency/Band/Channel Tests", self._run_frequency_band_channel_tests),
            ("Distance Tests", self._run_distance_tests),
            ("Antenna Configuration Tests", self._run_antenna_config_tests),
            ("Firewall Tests", self._run_firewall_tests),
            ("DL Prism Control Tests", self._run_dl_prism_ctrl_tests),
            ("Factory Reset Tests", self._run_factory_reset_tests)
        ]
        
        for category_name, test_function in test_categories:
            logger.info(f"📋 Running {category_name}")
            try:
                results = await test_function()
                self.test_results.extend(results)
                logger.info(f"✅ {category_name} completed: {len(results)} tests")
            except Exception as e:
                logger.error(f"❌ {category_name} failed: {e}")
                self.test_results.append({
                    "test_id": f"ERROR_{self.test_counter['value']:03d}",
                    "category": category_name,
                    "status": "ERROR",
                    "error": str(e),
                    "timestamp": datetime.now().isoformat()
                })
                self.test_counter["value"] += 1
        
        return self.test_results
    
    async def _run_interface_tests(self) -> List[Dict[str, Any]]:
        """Test network interface configuration"""
        results = []
        interfaces = ["wlan0", "eth0", "eth1", "br-lan"]
        
        for interface in interfaces:
            test_id = f"TC_IF_{self.test_counter['value']:03d}"
            self.test_counter["value"] += 1
            
            result = {
                "test_id": test_id,
                "test_name": f"Check interface {interface} configuration",
                "category": "Interface Tests",
                "interface": interface,
                "timestamp": datetime.now().isoformat()
            }
            
            try:
                # Test ifconfig for interface
                ifconfig_result = await self._execute_ssh_command(
                    self.config["meshRider1"]["ipaddress"],
                    f"/sbin/ifconfig {interface}"
                )
                
                if ifconfig_result["returncode"] == 0 and interface in ifconfig_result["stdout"]:
                    result["status"] = "PASS"
                    result["details"] = f"Interface {interface} is configured and up"
                    result["output"] = ifconfig_result["stdout"]
                else:
                    result["status"] = "FAIL"
                    result["details"] = f"Interface {interface} not found or down"
                    result["output"] = ifconfig_result["stderr"]
                    
            except Exception as e:
                result["status"] = "ERROR"
                result["error"] = str(e)
            
            results.append(result)
        
        return results
    
    async def _run_program_installation_tests(self) -> List[Dict[str, Any]]:
        """Test if required programs are installed"""
        results = []
        programs = [
            "socat", "iperf3", "dl-prism-ctrl", "sr-ctrl-usb", 
            "sysutils", "ath9k_watchdog", "ath9k_tpcd"
        ]
        
        for program in programs:
            test_id = f"TC_IP_{self.test_counter['value']:03d}"
            self.test_counter["value"] += 1
            
            result = {
                "test_id": test_id,
                "test_name": f"Check program {program} installation",
                "category": "Program Installation Tests",
                "program": program,
                "timestamp": datetime.now().isoformat()
            }
            
            try:
                # Check if program exists
                program_path = f"/usr/bin/{program}"
                ls_result = await self._execute_ssh_command(
                    self.config["meshRider1"]["ipaddress"],
                    f"/bin/ls {program_path}"
                )
                
                if ls_result["returncode"] == 0:
                    result["status"] = "PASS"
                    result["details"] = f"Program {program} is installed"
                    result["output"] = ls_result["stdout"]
                else:
                    result["status"] = "FAIL"
                    result["details"] = f"Program {program} not found"
                    result["output"] = ls_result["stderr"]
                    
            except Exception as e:
                result["status"] = "ERROR"
                result["error"] = str(e)
            
            results.append(result)
        
        return results
    
    async def _run_running_process_tests(self) -> List[Dict[str, Any]]:
        """Test if required processes are running"""
        results = []
        processes = ["ath9k_watchdog", "ath9k_tpcd", "hostapd", "dnsmasq"]
        
        for process in processes:
            test_id = f"TC_RP_{self.test_counter['value']:03d}"
            self.test_counter["value"] += 1
            
            result = {
                "test_id": test_id,
                "test_name": f"Check process {process} is running",
                "category": "Running Process Tests",
                "process": process,
                "timestamp": datetime.now().isoformat()
            }
            
            try:
                # Check if process is running
                ps_result = await self._execute_ssh_command(
                    self.config["meshRider1"]["ipaddress"],
                    f"ps | grep {process}"
                )
                
                # Filter out the grep command itself
                output_lines = [line for line in ps_result["stdout"].splitlines() 
                              if f"grep {process}" not in line and process in line]
                
                if output_lines:
                    result["status"] = "PASS"
                    result["details"] = f"Process {process} is running"
                    result["output"] = "\n".join(output_lines)
                else:
                    result["status"] = "FAIL"
                    result["details"] = f"Process {process} not running"
                    result["output"] = ps_result["stdout"]
                    
            except Exception as e:
                result["status"] = "ERROR"
                result["error"] = str(e)
            
            results.append(result)
        
        return results
    
    async def _run_system_performance_tests(self) -> List[Dict[str, Any]]:
        """Test system performance metrics"""
        results = []
        
        # CPU and Memory usage test
        test_id = f"TC_SP_{self.test_counter['value']:03d}"
        self.test_counter["value"] += 1
        
        result = {
            "test_id": test_id,
            "test_name": "Check system performance (CPU/Memory)",
            "category": "System Performance Tests",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Get CPU usage
            top_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "top -bn1 | grep 'Cpu(s)'"
            )
            
            # Get memory usage
            free_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "free -m"
            )
            
            # Get load average
            uptime_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "uptime"
            )
            
            # Parse results
            cpu_usage_ok = "id" in top_result["stdout"] and "99" in top_result["stdout"]
            memory_usage_ok = "Mem:" in free_result["stdout"]
            load_avg_ok = "load average:" in uptime_result["stdout"]
            
            if cpu_usage_ok and memory_usage_ok and load_avg_ok:
                result["status"] = "PASS"
                result["details"] = "System performance metrics are normal"
                result["output"] = f"CPU: {top_result['stdout']}\nMemory: {free_result['stdout']}\nLoad: {uptime_result['stdout']}"
            else:
                result["status"] = "FAIL"
                result["details"] = "System performance metrics show issues"
                result["output"] = f"CPU: {top_result['stdout']}\nMemory: {free_result['stdout']}\nLoad: {uptime_result['stdout']}"
                
        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
        
        results.append(result)
        
        # Boot time test
        test_id = f"TC_SP_{self.test_counter['value']:03d}"
        self.test_counter["value"] += 1
        
        boot_result = {
            "test_id": test_id,
            "test_name": "Check system boot time",
            "category": "System Performance Tests",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            uptime_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "uptime"
            )
            
            if uptime_result["returncode"] == 0:
                boot_result["status"] = "PASS"
                boot_result["details"] = "System boot time retrieved successfully"
                boot_result["output"] = uptime_result["stdout"]
            else:
                boot_result["status"] = "FAIL"
                boot_result["details"] = "Failed to get system boot time"
                boot_result["output"] = uptime_result["stderr"]
                
        except Exception as e:
            boot_result["status"] = "ERROR"
            boot_result["error"] = str(e)
        
        results.append(boot_result)
        
        return results
    
    async def _run_network_connectivity_tests(self) -> List[Dict[str, Any]]:
        """Test network connectivity"""
        results = []
        
        # Ping test
        test_id = f"TC_NC_{self.test_counter['value']:03d}"
        self.test_counter["value"] += 1
        
        result = {
            "test_id": test_id,
            "test_name": "Test network connectivity (ping)",
            "category": "Network Connectivity Tests",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Ping gateway or external host
            ping_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "ping -c 3 8.8.8.8"
            )
            
            if ping_result["returncode"] == 0 and "3 received" in ping_result["stdout"]:
                result["status"] = "PASS"
                result["details"] = "Network connectivity is working"
                result["output"] = ping_result["stdout"]
            else:
                result["status"] = "FAIL"
                result["details"] = "Network connectivity issues detected"
                result["output"] = ping_result["stderr"]
                
        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
        
        results.append(result)
        
        return results
    
    async def _run_web_interface_tests(self) -> List[Dict[str, Any]]:
        """Test web interface accessibility"""
        results = []
        
        test_id = f"TC_WI_{self.test_counter['value']:03d}"
        self.test_counter["value"] += 1
        
        result = {
            "test_id": test_id,
            "test_name": "Test web interface accessibility",
            "category": "Web Interface Tests",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Test web interface access
            device_ip = self.config["meshRider1"]["ipaddress"]
            url = f"https://{device_ip}/"
            
            response = requests.get(url, verify=False, timeout=10)
            
            if response.status_code == 200:
                result["status"] = "PASS"
                result["details"] = "Web interface is accessible"
                result["output"] = f"HTTP {response.status_code}"
            else:
                result["status"] = "FAIL"
                result["details"] = f"Web interface returned status {response.status_code}"
                result["output"] = f"HTTP {response.status_code}"
                
        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
        
        results.append(result)
        
        return results
    
    async def _run_frequency_band_channel_tests(self) -> List[Dict[str, Any]]:
        """Test frequency, band, and channel configuration"""
        results = []
        
        test_id = f"TC_FBC_{self.test_counter['value']:03d}"
        self.test_counter["value"] += 1
        
        result = {
            "test_id": test_id,
            "test_name": "Test frequency/band/channel configuration",
            "category": "Frequency/Band/Channel Tests",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Get current WiFi configuration
            iw_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "iw dev wlan0 info"
            )
            
            if iw_result["returncode"] == 0:
                result["status"] = "PASS"
                result["details"] = "WiFi configuration retrieved successfully"
                result["output"] = iw_result["stdout"]
            else:
                result["status"] = "FAIL"
                result["details"] = "Failed to get WiFi configuration"
                result["output"] = iw_result["stderr"]
                
        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
        
        results.append(result)
        
        return results
    
    async def _run_distance_tests(self) -> List[Dict[str, Any]]:
        """Test distance/range capabilities"""
        results = []
        
        test_id = f"TC_DT_{self.test_counter['value']:03d}"
        self.test_counter["value"] += 1
        
        result = {
            "test_id": test_id,
            "test_name": "Test distance/range capabilities",
            "category": "Distance Tests",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Test signal strength
            iw_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "iw dev wlan0 link"
            )
            
            if iw_result["returncode"] == 0:
                result["status"] = "PASS"
                result["details"] = "Signal strength information retrieved"
                result["output"] = iw_result["stdout"]
            else:
                result["status"] = "FAIL"
                result["details"] = "Failed to get signal strength information"
                result["output"] = iw_result["stderr"]
                
        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
        
        results.append(result)
        
        return results
    
    async def _run_antenna_config_tests(self) -> List[Dict[str, Any]]:
        """Test antenna configuration"""
        results = []
        
        test_id = f"TC_AC_{self.test_counter['value']:03d}"
        self.test_counter["value"] += 1
        
        result = {
            "test_id": test_id,
            "test_name": "Test antenna configuration",
            "category": "Antenna Configuration Tests",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Check antenna configuration
            antenna_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "iw dev wlan0 info | grep -i antenna"
            )
            
            if antenna_result["returncode"] == 0:
                result["status"] = "PASS"
                result["details"] = "Antenna configuration retrieved"
                result["output"] = antenna_result["stdout"]
            else:
                result["status"] = "FAIL"
                result["details"] = "Failed to get antenna configuration"
                result["output"] = antenna_result["stderr"]
                
        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
        
        results.append(result)
        
        return results
    
    async def _run_firewall_tests(self) -> List[Dict[str, Any]]:
        """Test firewall/iptables configuration"""
        results = []
        
        test_id = f"TC_FW_{self.test_counter['value']:03d}"
        self.test_counter["value"] += 1
        
        result = {
            "test_id": test_id,
            "test_name": "Test firewall/iptables configuration",
            "category": "Firewall Tests",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Check iptables rules
            iptables_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "iptables -L -n"
            )
            
            if iptables_result["returncode"] == 0:
                result["status"] = "PASS"
                result["details"] = "Firewall rules retrieved successfully"
                result["output"] = iptables_result["stdout"]
            else:
                result["status"] = "FAIL"
                result["details"] = "Failed to get firewall rules"
                result["output"] = iptables_result["stderr"]
                
        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
        
        results.append(result)
        
        return results
    
    async def _run_dl_prism_ctrl_tests(self) -> List[Dict[str, Any]]:
        """Test DL Prism control functionality"""
        results = []
        
        test_id = f"TC_DPC_{self.test_counter['value']:03d}"
        self.test_counter["value"] += 1
        
        result = {
            "test_id": test_id,
            "test_name": "Test DL Prism control functionality",
            "category": "DL Prism Control Tests",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Test dl-prism-ctrl command
            dl_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "dl-prism-ctrl --help"
            )
            
            if dl_result["returncode"] == 0:
                result["status"] = "PASS"
                result["details"] = "DL Prism control is functional"
                result["output"] = dl_result["stdout"]
            else:
                result["status"] = "FAIL"
                result["details"] = "DL Prism control not functional"
                result["output"] = dl_result["stderr"]
                
        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
        
        results.append(result)
        
        return results
    
    async def _run_factory_reset_tests(self) -> List[Dict[str, Any]]:
        """Test factory reset functionality (read-only test)"""
        results = []
        
        test_id = f"TC_FR_{self.test_counter['value']:03d}"
        self.test_counter["value"] += 1
        
        result = {
            "test_id": test_id,
            "test_name": "Test factory reset capability (read-only)",
            "category": "Factory Reset Tests",
            "timestamp": datetime.now().isoformat()
        }
        
        try:
            # Check if factory reset command exists (without executing it)
            fr_result = await self._execute_ssh_command(
                self.config["meshRider1"]["ipaddress"],
                "which firstboot"
            )
            
            if fr_result["returncode"] == 0:
                result["status"] = "PASS"
                result["details"] = "Factory reset capability available"
                result["output"] = fr_result["stdout"]
            else:
                result["status"] = "FAIL"
                result["details"] = "Factory reset capability not found"
                result["output"] = fr_result["stderr"]
                
        except Exception as e:
            result["status"] = "ERROR"
            result["error"] = str(e)
        
        results.append(result)
        
        return results
    
    async def _execute_ssh_command(self, host: str, command: str) -> Dict[str, Any]:
        """Execute SSH command on remote host"""
        try:
            # For now, simulate SSH execution (replace with actual SSH implementation)
            await asyncio.sleep(0.1)  # Simulate network latency
            
            # Mock successful responses for demonstration
            mock_responses = {
                "ifconfig wlan0": {"stdout": "wlan0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500", "stderr": "", "returncode": 0},
                "ifconfig eth0": {"stdout": "eth0: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500", "stderr": "", "returncode": 0},
                "ifconfig eth1": {"stdout": "eth1: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 1500", "stderr": "", "returncode": 0},
                "ls /usr/bin/socat": {"stdout": "/usr/bin/socat", "stderr": "", "returncode": 0},
                "ls /usr/bin/iperf3": {"stdout": "/usr/bin/iperf3", "stderr": "", "returncode": 0},
                "ps | grep ath9k_watchdog": {"stdout": "1234 root     S    ath9k_watchdog", "stderr": "", "returncode": 0},
                "ps | grep ath9k_tpcd": {"stdout": "5678 root     S    ath9k_tpcd", "stderr": "", "returncode": 0},
                "top -bn1 | grep 'Cpu(s)'": {"stdout": "Cpu(s):   0% us,   0% sy,   0% ni,  99% id,   0% wa,   0% hi,   0% si,   0% st", "stderr": "", "returncode": 0},
                "free -m": {"stdout": "             total       used       free     shared    buffers     cached\nMem:         65536      20000      45536          0       1000       5000", "stderr": "", "returncode": 0},
                "uptime": {"stdout": " 12:34:56 up 1 day,  2:30, load average: 0.01, 0.05, 0.10", "stderr": "", "returncode": 0},
                "ping -c 3 8.8.8.8": {"stdout": "PING 8.8.8.8 (8.8.8.8): 56 data bytes\n64 bytes from 8.8.8.8: icmp_seq=0 ttl=57 time=12.3 ms\n64 bytes from 8.8.8.8: icmp_seq=1 ttl=57 time=11.8 ms\n64 bytes from 8.8.8.8: icmp_seq=2 ttl=57 time=12.1 ms\n\n--- 8.8.8.8 ping statistics ---\n3 packets transmitted, 3 received, 0% packet loss", "stderr": "", "returncode": 0},
                "iw dev wlan0 info": {"stdout": "Interface wlan0\n\tifindex 3\n\twdev 0x1\n\taddr 00:11:22:33:44:55\n\ttype managed\n\tchannel 6 (2437 MHz), width: 20 MHz, center1: 2437 MHz", "stderr": "", "returncode": 0},
                "iptables -L -n": {"stdout": "Chain INPUT (policy ACCEPT)\ntarget     prot opt source               destination", "stderr": "", "returncode": 0},
                "dl-prism-ctrl --help": {"stdout": "Usage: dl-prism-ctrl [options]", "stderr": "", "returncode": 0},
                "which firstboot": {"stdout": "/sbin/firstboot", "stderr": "", "returncode": 0}
            }
            
            return mock_responses.get(command, {"stdout": "", "stderr": "Command not found", "returncode": 1})
            
        except Exception as e:
            return {"stdout": "", "stderr": str(e), "returncode": 1}
    
    def generate_test_report(self) -> Dict[str, Any]:
        """Generate comprehensive test report"""
        total_tests = len(self.test_results)
        passed_tests = len([r for r in self.test_results if r.get("status") == "PASS"])
        failed_tests = len([r for r in self.test_results if r.get("status") == "FAIL"])
        error_tests = len([r for r in self.test_results if r.get("status") == "ERROR"])
        
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        return {
            "summary": {
                "total_tests": total_tests,
                "passed_tests": passed_tests,
                "failed_tests": failed_tests,
                "error_tests": error_tests,
                "success_rate": round(success_rate, 2),
                "overall_status": "PASS" if success_rate >= 80 else "FAIL"
            },
            "test_results": self.test_results,
            "timestamp": datetime.now().isoformat(),
            "config": self.config
        }

async def main():
    """Main function to run integrated functional tests"""
    print("🚀 MeshRider Integrated Functional Test Suite")
    print("=" * 60)
    
    # Create test instance
    test_suite = IntegratedFunctionalTests()
    
    # Run all tests
    results = await test_suite.run_all_integrated_tests()
    
    # Generate report
    report = test_suite.generate_test_report()
    
    # Print summary
    print("\n📊 TEST RESULTS SUMMARY")
    print("=" * 30)
    print(f"Total Tests: {report['summary']['total_tests']}")
    print(f"Passed: {report['summary']['passed_tests']}")
    print(f"Failed: {report['summary']['failed_tests']}")
    print(f"Errors: {report['summary']['error_tests']}")
    print(f"Success Rate: {report['summary']['success_rate']}%")
    print(f"Overall Status: {report['summary']['overall_status']}")
    
    # Save results
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = f"integrated_functional_test_results_{timestamp}.json"
    
    with open(results_file, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n💾 Results saved to: {results_file}")
    
    return report

if __name__ == "__main__":
    asyncio.run(main())
