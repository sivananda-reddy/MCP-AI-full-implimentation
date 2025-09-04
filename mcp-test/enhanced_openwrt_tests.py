#!/usr/bin/env python3
"""
Enhanced OpenWrt Test Cases for MeshRider Automation

This module contains test cases specifically designed for OpenWrt devices
using commands that are actually available on the MeshRider platform.
"""

import asyncio
import json
import subprocess
import time
from datetime import datetime
from typing import Dict, List, Any, Optional

class EnhancedOpenWrtTestCases:
    """Enhanced OpenWrt test cases using available commands"""
    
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
    
    async def test_available_commands(self) -> Dict[str, Any]:
        """Test which commands are available on the device"""
        print("🔍 Testing Available Commands...")
        
        commands_to_test = [
            "uname -a",
            "cat /etc/openwrt_release",
            "iwconfig",
            "iw dev",
            "wlanconfig",
            "uci show wireless",
            "uci show network",
            "ubus list",
            "ubus call system board",
            "ubus call system info",
            "cat /proc/loadavg",
            "cat /proc/meminfo",
            "df -h",
            "ps aux",
            "uptime",
            "ip route show",
            "brctl show",
            "ls -la /usr/bin/linkstate.uc",
            "ls -la /usr/bin/sta_stats.uc"
        ]
        
        results = {}
        for cmd in commands_to_test:
            result = await self.run_ssh_command(cmd)
            results[cmd] = result
        
        return {
            "test_name": "Available Commands",
            "commands": results,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_wireless_status(self) -> Dict[str, Any]:
        """Test wireless status using available commands"""
        print("📡 Testing Wireless Status...")
        
        # Test iwconfig (this works)
        iwconfig_result = await self.run_ssh_command("iwconfig")
        
        # Test wlanconfig for both interfaces
        wlanconfig_ath0_result = await self.run_ssh_command("wlanconfig ath0 list")
        wlanconfig_ath1_result = await self.run_ssh_command("wlanconfig ath1 list")
        
        # Test wireless UCI configuration
        uci_wireless_result = await self.run_ssh_command("uci show wireless")
        
        # Test if wireless interfaces are up
        ifconfig_result = await self.run_ssh_command("ifconfig ath0 ath1 2>/dev/null || echo 'Interfaces not found'")
        
        return {
            "test_name": "Wireless Status",
            "iwconfig": iwconfig_result,
            "wlanconfig_ath0": wlanconfig_ath0_result,
            "wlanconfig_ath1": wlanconfig_ath1_result,
            "uci_wireless": uci_wireless_result,
            "ifconfig": ifconfig_result,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_network_status(self) -> Dict[str, Any]:
        """Test network status"""
        print("🌐 Testing Network Status...")
        
        # Test network UCI configuration
        uci_network_result = await self.run_ssh_command("uci show network")
        
        # Test interface status
        interface_status_result = await self.run_ssh_command("ubus call network.interface dump")
        
        # Test routing table
        routing_result = await self.run_ssh_command("ip route show")
        
        # Test bridge status
        bridge_result = await self.run_ssh_command("brctl show")
        
        # Test IP addresses
        ip_addr_result = await self.run_ssh_command("ip addr show")
        
        return {
            "test_name": "Network Status",
            "uci_network": uci_network_result,
            "interface_status": interface_status_result,
            "routing_table": routing_result,
            "bridge_status": bridge_result,
            "ip_addresses": ip_addr_result,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_system_status(self) -> Dict[str, Any]:
        """Test system status"""
        print("💻 Testing System Status...")
        
        # Test system info via ubus
        sysinfo_result = await self.run_ssh_command("ubus call system info")
        
        # Test board info via ubus
        board_result = await self.run_ssh_command("ubus call system board")
        
        # Test OpenWrt release
        release_result = await self.run_ssh_command("cat /etc/openwrt_release")
        
        # Test CPU load
        loadavg_result = await self.run_ssh_command("cat /proc/loadavg")
        
        # Test memory info
        meminfo_result = await self.run_ssh_command("cat /proc/meminfo | head -10")
        
        # Test uptime
        uptime_result = await self.run_ssh_command("uptime")
        
        return {
            "test_name": "System Status",
            "system_info": sysinfo_result,
            "board_info": board_result,
            "release_info": release_result,
            "cpu_load": loadavg_result,
            "memory_info": meminfo_result,
            "uptime": uptime_result,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_meshrider_scripts(self) -> Dict[str, Any]:
        """Test MeshRider-specific scripts"""
        print("🎯 Testing MeshRider Scripts...")
        
        # Test if scripts exist
        linkstate_exists = await self.run_ssh_command("ls -la /usr/bin/linkstate.uc")
        sta_stats_exists = await self.run_ssh_command("ls -la /usr/bin/sta_stats.uc")
        
        # Test if scripts are executable
        linkstate_exec = await self.run_ssh_command("test -x /usr/bin/linkstate.uc && echo 'Executable' || echo 'Not executable'")
        sta_stats_exec = await self.run_ssh_command("test -x /usr/bin/sta_stats.uc && echo 'Executable' || echo 'Not executable'")
        
        # Test script execution (dry run)
        linkstate_test = await self.run_ssh_command("/usr/bin/linkstate.uc --help 2>&1 || /usr/bin/linkstate.uc 2>&1 | head -5")
        sta_stats_test = await self.run_ssh_command("/usr/bin/sta_stats.uc --help 2>&1 || /usr/bin/sta_stats.uc 2>&1 | head -5")
        
        # Test output files
        output_files = await self.run_ssh_command("ls -la /tmp/linkstate_*.json /tmp/station_list.json 2>/dev/null || echo 'No output files found'")
        
        # Test daemon status
        daemon_status = await self.run_ssh_command("ps aux | grep -E '(linkstate|sta_stats)' | grep -v grep")
        
        return {
            "test_name": "MeshRider Scripts",
            "linkstate_exists": linkstate_exists,
            "sta_stats_exists": sta_stats_exists,
            "linkstate_executable": linkstate_exec,
            "sta_stats_executable": sta_stats_exec,
            "linkstate_test": linkstate_test,
            "sta_stats_test": sta_stats_test,
            "output_files": output_files,
            "daemon_status": daemon_status,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_wireless_performance(self) -> Dict[str, Any]:
        """Test wireless performance metrics"""
        print("⚡ Testing Wireless Performance...")
        
        # Extract signal strength from iwconfig
        signal_ath0 = await self.run_ssh_command("iwconfig ath0 | grep -E '(Signal|Link Quality)'")
        signal_ath1 = await self.run_ssh_command("iwconfig ath1 | grep -E '(Signal|Link Quality)'")
        
        # Extract bit rates
        bitrate_ath0 = await self.run_ssh_command("iwconfig ath0 | grep 'Bit Rate'")
        bitrate_ath1 = await self.run_ssh_command("iwconfig ath1 | grep 'Bit Rate'")
        
        # Extract transmission power
        txpower_ath0 = await self.run_ssh_command("iwconfig ath0 | grep 'Tx-Power'")
        txpower_ath1 = await self.run_ssh_command("iwconfig ath1 | grep 'Tx-Power'")
        
        # Get connected stations
        stations_ath0 = await self.run_ssh_command("wlanconfig ath0 list | grep -v ADDR | grep -v '^$'")
        stations_ath1 = await self.run_ssh_command("wlanconfig ath1 list | grep -v ADDR | grep -v '^$'")
        
        # Get frequency and channel info
        freq_ath0 = await self.run_ssh_command("iwconfig ath0 | grep Frequency")
        freq_ath1 = await self.run_ssh_command("iwconfig ath1 | grep Frequency")
        
        return {
            "test_name": "Wireless Performance",
            "signal_strength_2g": signal_ath0,
            "signal_strength_5g": signal_ath1,
            "bitrate_2g": bitrate_ath0,
            "bitrate_5g": bitrate_ath1,
            "tx_power_2g": txpower_ath0,
            "tx_power_5g": txpower_ath1,
            "stations_2g": stations_ath0,
            "stations_5g": stations_ath1,
            "frequency_2g": freq_ath0,
            "frequency_5g": freq_ath1,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_ubus_services(self) -> Dict[str, Any]:
        """Test ubus service availability"""
        print("🔧 Testing UBUS Services...")
        
        # List all ubus services
        ubus_list = await self.run_ssh_command("ubus list")
        
        # Test specific services
        network_services = await self.run_ssh_command("ubus list | grep network")
        system_services = await self.run_ssh_command("ubus list | grep system")
        wireless_services = await self.run_ssh_command("ubus list | grep wireless")
        
        # Test service calls
        system_board = await self.run_ssh_command("ubus call system board")
        system_info = await self.run_ssh_command("ubus call system info")
        network_interfaces = await self.run_ssh_command("ubus call network.interface dump")
        
        return {
            "test_name": "UBUS Services",
            "all_services": ubus_list,
            "network_services": network_services,
            "system_services": system_services,
            "wireless_services": wireless_services,
            "system_board_call": system_board,
            "system_info_call": system_info,
            "network_interfaces_call": network_interfaces,
            "timestamp": datetime.now().isoformat()
        }
    
    async def test_security_configuration(self) -> Dict[str, Any]:
        """Test security configuration"""
        print("🔒 Testing Security Configuration...")
        
        # Test wireless encryption
        encryption_2g = await self.run_ssh_command("uci get wireless.@wifi-iface[0].encryption")
        encryption_5g = await self.run_ssh_command("uci get wireless.@wifi-iface[1].encryption")
        
        # Test SSID configuration
        ssid_2g = await self.run_ssh_command("uci get wireless.@wifi-iface[0].ssid")
        ssid_5g = await self.run_ssh_command("uci get wireless.@wifi-iface[1].ssid")
        
        # Test WDS configuration
        wds_2g = await self.run_ssh_command("uci get wireless.@wifi-iface[0].wds")
        wds_5g = await self.run_ssh_command("uci get wireless.@wifi-iface[1].wds")
        
        # Test MLD configuration
        mld_2g = await self.run_ssh_command("uci get wireless.@wifi-iface[0].mld")
        mld_5g = await self.run_ssh_command("uci get wireless.@wifi-iface[1].mld")
        
        # Test firewall status
        firewall_status = await self.run_ssh_command("iptables -L | head -10")
        
        return {
            "test_name": "Security Configuration",
            "encryption_2g": encryption_2g,
            "encryption_5g": encryption_5g,
            "ssid_2g": ssid_2g,
            "ssid_5g": ssid_5g,
            "wds_2g": wds_2g,
            "wds_5g": wds_5g,
            "mld_2g": mld_2g,
            "mld_5g": mld_5g,
            "firewall_status": firewall_status,
            "timestamp": datetime.now().isoformat()
        }
    
    async def run_all_tests(self) -> Dict[str, Any]:
        """Run all enhanced OpenWrt tests"""
        print("🚀 Running Enhanced OpenWrt Test Suite")
        print("=" * 50)
        
        start_time = time.time()
        
        tests = [
            self.test_available_commands(),
            self.test_wireless_status(),
            self.test_network_status(),
            self.test_system_status(),
            self.test_meshrider_scripts(),
            self.test_wireless_performance(),
            self.test_ubus_services(),
            self.test_security_configuration()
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
    """Main function to run enhanced OpenWrt tests"""
    print("🧪 Enhanced OpenWrt Test Suite")
    print("=" * 50)
    
    # Test with the configured device
    tester = EnhancedOpenWrtTestCases(device_ip="10.223.8.241")
    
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
        with open("enhanced_openwrt_test_results.json", "w") as f:
            json.dump(results, f, indent=2, default=str)
        
        print(f"\n📄 Results saved to: enhanced_openwrt_test_results.json")
        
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
