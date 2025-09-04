#!/usr/bin/env python3
"""
OpenWrt-Specific Test Cases for MeshRider Automation

This module contains test cases specifically designed for OpenWrt devices
based on real device data from the MeshRider platform.
"""

import asyncio
import json
import subprocess
import time
from datetime import datetime
from typing import Dict, List, Any, Optional

class OpenWrtDeviceTestCases:
    """OpenWrt-specific test cases based on real device data"""
    
    def __init__(self, device_ip: str = "10.223.8.241", username: str = "root"):
        self.device_ip = device_ip
        self.username = username
        self.ssh_options = "-o ConnectTimeout=10 -o StrictHostKeyChecking=no"
        
    async def run_ssh_command(self, command: str) -> Dict[str, Any]:
        """Run SSH command on OpenWrt device"""
        try:
            ssh_cmd = f"ssh {self.ssh_options} {self.username}@{self.device_ip} '{command}'"
            result = await asyncio.create_subprocess_exec(
                *ssh_cmd.split(),
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            stdout, stderr = await result.communicate()
            
            return {
                "success": result.returncode == 0,
                "stdout": stdout.decode('utf-8', errors='ignore'),
                "stderr": stderr.decode('utf-8', errors='ignore'),
                "returncode": result.returncode
            }
        except Exception as e:
            return {
                "success": False,
                "stdout": "",
                "stderr": str(e),
                "returncode": -1
            }
    
    async def test_system_info(self) -> Dict[str, Any]:
        """Test system information retrieval"""
        print("🔍 Testing System Information...")
        
        # Test uname
        uname_result = await self.run_ssh_command("uname -a")
        
        # Test OpenWrt release info
        release_result = await self.run_ssh_command("cat /etc/openwrt_release")
        
        # Test system board info
        board_result = await self.run_ssh_command("ubus call system board")
        
        # Test system info
        sysinfo_result = await self.run_ssh_command("ubus call system info")
        
        return {
            "test_name": "System Information",
            "uname": uname_result,
            "release_info": release_result,
            "board_info": board_result,
            "system_info": sysinfo_result,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_wireless_interfaces(self) -> Dict[str, Any]:
        """Test wireless interface discovery and configuration"""
        print("📡 Testing Wireless Interfaces...")
        
        # Test iwconfig
        iwconfig_result = await self.run_ssh_command("iwconfig")
        
        # Test iw dev
        iwdev_result = await self.run_ssh_command("iw dev")
        
        # Test wireless UCI configuration
        uci_wireless_result = await self.run_ssh_command("uci show wireless")
        
        # Test wlanconfig for ath0
        wlanconfig_ath0_result = await self.run_ssh_command("wlanconfig ath0 list")
        
        # Test wlanconfig for ath1
        wlanconfig_ath1_result = await self.run_ssh_command("wlanconfig ath1 list")
        
        return {
            "test_name": "Wireless Interfaces",
            "iwconfig": iwconfig_result,
            "iw_dev": iwdev_result,
            "uci_wireless": uci_wireless_result,
            "wlanconfig_ath0": wlanconfig_ath0_result,
            "wlanconfig_ath1": wlanconfig_ath1_result,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_network_configuration(self) -> Dict[str, Any]:
        """Test network configuration"""
        print("🌐 Testing Network Configuration...")
        
        # Test network UCI configuration
        uci_network_result = await self.run_ssh_command("uci show network")
        
        # Test interface status
        interface_status_result = await self.run_ssh_command("ubus call network.interface dump")
        
        # Test routing table
        routing_result = await self.run_ssh_command("ip route show")
        
        # Test bridge status
        bridge_result = await self.run_ssh_command("brctl show")
        
        return {
            "test_name": "Network Configuration",
            "uci_network": uci_network_result,
            "interface_status": interface_status_result,
            "routing_table": routing_result,
            "bridge_status": bridge_result,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_wireless_performance(self) -> Dict[str, Any]:
        """Test wireless performance metrics"""
        print("⚡ Testing Wireless Performance...")
        
        # Test signal strength
        signal_result = await self.run_ssh_command("iwconfig ath0 | grep -E '(Signal|Link Quality)'")
        signal_result2 = await self.run_ssh_command("iwconfig ath1 | grep -E '(Signal|Link Quality)'")
        
        # Test channel information
        channel_result = await self.run_ssh_command("iw dev ath0 info | grep -E '(channel|width|center)'")
        channel_result2 = await self.run_ssh_command("iw dev ath1 info | grep -E '(channel|width|center)'")
        
        # Test transmission power
        txpower_result = await self.run_ssh_command("iw dev ath0 info | grep txpower")
        txpower_result2 = await self.run_ssh_command("iw dev ath1 info | grep txpower")
        
        # Test connected stations
        stations_result = await self.run_ssh_command("wlanconfig ath0 list | grep -v ADDR")
        stations_result2 = await self.run_ssh_command("wlanconfig ath1 list | grep -v ADDR")
        
        return {
            "test_name": "Wireless Performance",
            "signal_strength_2g": signal_result,
            "signal_strength_5g": signal_result2,
            "channel_info_2g": channel_result,
            "channel_info_5g": channel_result2,
            "tx_power_2g": txpower_result,
            "tx_power_5g": txpower_result2,
            "connected_stations_2g": stations_result,
            "connected_stations_5g": stations_result2,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_system_resources(self) -> Dict[str, Any]:
        """Test system resource usage"""
        print("💾 Testing System Resources...")
        
        # Test CPU load
        loadavg_result = await self.run_ssh_command("cat /proc/loadavg")
        
        # Test memory usage
        meminfo_result = await self.run_ssh_command("cat /proc/meminfo | head -10")
        
        # Test disk usage
        disk_result = await self.run_ssh_command("df -h")
        
        # Test process count
        process_result = await self.run_ssh_command("ps aux | wc -l")
        
        # Test uptime
        uptime_result = await self.run_ssh_command("uptime")
        
        return {
            "test_name": "System Resources",
            "cpu_load": loadavg_result,
            "memory_info": meminfo_result,
            "disk_usage": disk_result,
            "process_count": process_result,
            "uptime": uptime_result,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_wireless_security(self) -> Dict[str, Any]:
        """Test wireless security configuration"""
        print("🔒 Testing Wireless Security...")
        
        # Test encryption settings
        encryption_result = await self.run_ssh_command("uci get wireless.@wifi-iface[0].encryption")
        encryption_result2 = await self.run_ssh_command("uci get wireless.@wifi-iface[1].encryption")
        
        # Test SSID configuration
        ssid_result = await self.run_ssh_command("uci get wireless.@wifi-iface[0].ssid")
        ssid_result2 = await self.run_ssh_command("uci get wireless.@wifi-iface[1].ssid")
        
        # Test WDS configuration
        wds_result = await self.run_ssh_command("uci get wireless.@wifi-iface[0].wds")
        wds_result2 = await self.run_ssh_command("uci get wireless.@wifi-iface[1].wds")
        
        # Test MLD configuration
        mld_result = await self.run_ssh_command("uci get wireless.@wifi-iface[0].mld")
        mld_result2 = await self.run_ssh_command("uci get wireless.@wifi-iface[1].mld")
        
        return {
            "test_name": "Wireless Security",
            "encryption_2g": encryption_result,
            "encryption_5g": encryption_result2,
            "ssid_2g": ssid_result,
            "ssid_5g": ssid_result2,
            "wds_2g": wds_result,
            "wds_5g": wds_result2,
            "mld_2g": mld_result,
            "mld_5g": mld_result2,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_ubus_services(self) -> Dict[str, Any]:
        """Test ubus service availability"""
        print("🔧 Testing UBUS Services...")
        
        # List available ubus services
        ubus_list_result = await self.run_ssh_command("ubus list")
        
        # Test network services
        network_services_result = await self.run_ssh_command("ubus list | grep network")
        
        # Test system services
        system_services_result = await self.run_ssh_command("ubus list | grep system")
        
        # Test wireless services
        wireless_services_result = await self.run_ssh_command("ubus list | grep wireless")
        
        return {
            "test_name": "UBUS Services",
            "all_services": ubus_list_result,
            "network_services": network_services_result,
            "system_services": system_services_result,
            "wireless_services": wireless_services_result,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_meshrider_specific(self) -> Dict[str, Any]:
        """Test MeshRider-specific functionality"""
        print("🎯 Testing MeshRider-Specific Features...")
        
        # Test if linkstate.uc exists and works
        linkstate_result = await self.run_ssh_command("ls -la /usr/bin/linkstate.uc")
        
        # Test if sta_stats.uc exists
        sta_stats_result = await self.run_ssh_command("ls -la /usr/bin/sta_stats.uc")
        
        # Test linkstate daemon status
        linkstate_daemon_result = await self.run_ssh_command("ps aux | grep linkstate")
        
        # Test if output files exist
        output_files_result = await self.run_ssh_command("ls -la /tmp/linkstate_*.json /tmp/station_list.json 2>/dev/null || echo 'No output files found'")
        
        # Test ubus events
        ubus_events_result = await self.run_ssh_command("ubus listen network.interface 2>&1 | head -5 & sleep 2; kill %1 2>/dev/null || true")
        
        return {
            "test_name": "MeshRider-Specific",
            "linkstate_script": linkstate_result,
            "sta_stats_script": sta_stats_result,
            "linkstate_daemon": linkstate_daemon_result,
            "output_files": output_files_result,
            "ubus_events": ubus_events_result,
            "timestamp": datetime.now().isoformat()
        }
    
    async def run_all_tests(self) -> Dict[str, Any]:
        """Run all OpenWrt-specific tests"""
        print("🚀 Running OpenWrt-Specific Test Suite")
        print("=" * 50)
        
        start_time = time.time()
        
        tests = [
            self.test_system_info(),
            self.test_wireless_interfaces(),
            self.test_network_configuration(),
            self.test_wireless_performance(),
            self.test_system_resources(),
            self.test_wireless_security(),
            self.test_ubus_services(),
            self.test_meshrider_specific()
        ]
        
        results = await asyncio.gather(*tests, return_exceptions=True)
        
        execution_time = time.time() - start_time
        
        # Process results
        test_results = {}
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                test_results[f"test_{i}"] = {
                    "success": False,
                    "error": str(result),
                    "timestamp": datetime.now().isoformat()
                }
            else:
                test_results[result["test_name"]] = result
        
        # Generate summary
        successful_tests = sum(1 for result in test_results.values() if result.get("success", True))
        total_tests = len(test_results)
        
        summary = {
            "total_tests": total_tests,
            "successful_tests": successful_tests,
            "failed_tests": total_tests - successful_tests,
            "success_rate": successful_tests / total_tests if total_tests > 0 else 0,
            "execution_time": execution_time,
            "device_ip": self.device_ip,
            "timestamp": datetime.now().isoformat(),
            "results": test_results
        }
        
        return summary

async def main():
    """Main function to run OpenWrt tests"""
    print("🧪 OpenWrt-Specific Test Suite")
    print("=" * 50)
    
    # Test with the configured device
    tester = OpenWrtDeviceTestCases(device_ip="10.223.8.241")
    
    try:
        results = await tester.run_all_tests()
        
        # Print summary
        print(f"\n📊 Test Summary:")
        print(f"   📱 Device: {results['device_ip']}")
        print(f"   🧪 Total Tests: {results['total_tests']}")
        print(f"   ✅ Successful: {results['successful_tests']}")
        print(f"   ❌ Failed: {results['failed_tests']}")
        print(f"   📈 Success Rate: {results['success_rate']:.1%}")
        print(f"   ⏱️  Execution Time: {results['execution_time']:.2f} seconds")
        
        # Save results
        with open("openwrt_test_results.json", "w") as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\n📄 Results saved to: openwrt_test_results.json")
        
        # Print detailed results for failed tests
        if results['failed_tests'] > 0:
            print(f"\n❌ Failed Tests:")
            for test_name, result in results['results'].items():
                if not result.get("success", True):
                    print(f"   • {test_name}")
        
        return 0 if results['success_rate'] >= 0.8 else 1
        
    except Exception as e:
        print(f"❌ Test suite failed: {e}")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
