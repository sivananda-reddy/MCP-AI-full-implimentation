#!/usr/bin/env python3
"""
Configuration file for MeshRider Automation Testing Solution

This file contains all configuration settings for the MeshRider MCP Foundation
including AI models, device settings, automation parameters, and test scenarios.
"""

import os
from typing import Dict, List, Any

class MeshRiderConfig:
    """Configuration class for MeshRider automation system"""
    
    # AI Model Configuration
    AI_MODELS = {
        "gpt4": {
            "enabled": True,
            "api_key_env": "OPENAI_API_KEY",
            "model": "gpt-4",
            "max_tokens": 2000,
            "temperature": 0.7,
            "confidence_threshold": 0.8
        },
        "gemini": {
            "enabled": True,
            "api_key_env": "GOOGLE_API_KEY",
            "model": "gemini-pro",
            "max_tokens": 2000,
            "temperature": 0.7,
            "confidence_threshold": 0.8
        },
        "claude": {
            "enabled": True,
            "api_key_env": "ANTHROPIC_API_KEY",
            "model": "claude-3-sonnet-20240229",
            "max_tokens": 2000,
            "temperature": 0.7,
            "confidence_threshold": 0.8
        },
        "copilot": {
            "enabled": True,
            "api_key_env": "GITHUB_COPILOT_KEY",
            "model": "copilot",
            "max_tokens": 2000,
            "temperature": 0.7,
            "confidence_threshold": 0.8
        }
    }
    
    # Device Discovery Configuration
    DEVICE_DISCOVERY = {
        "scan_timeout": 30,  # seconds
        "retry_attempts": 3,
        "network_ranges": [
            "10.223.8.241/16",
            "10.223.8.187/16",
            "10.0.0.0/24"
        ],
        "device_types": [
            "access_point",
            "station", 
            "repeater",
            "bridge",
            "gateway"
        ],
        "discovery_methods": [
            "ping_scan",
            "arp_scan",
            "dhcp_lease",
            "mdns_discovery"
        ]
    }
    
    # Test Scenario Configuration
    TEST_SCENARIOS = {
        "wifi_config": {
            "enabled": True,
            "priority": "high",
            "timeout": 60,
            "retry_attempts": 2,
            "parameters": {
                "channels": [1, 6, 11, 36, 40, 44, 48, 52, 56, 60, 64, 100, 104, 108, 112, 116, 120, 124, 128, 132, 136, 140, 144, 149, 153, 157, 161, 165],
                "bandwidths": [20, 40, 80, 160],
                "security_modes": ["WPA2", "WPA3", "Open"]
            }
        },
        "mesh_config": {
            "enabled": True,
            "priority": "high",
            "timeout": 120,
            "retry_attempts": 3,
            "parameters": {
                "mesh_protocols": ["802.11s", "BATMAN-ADV", "OLSR"],
                "routing_algorithms": ["AODV", "DSR", "OLSR"],
                "topology_types": ["star", "mesh", "tree"]
            }
        },
        "security_config": {
            "enabled": True,
            "priority": "critical",
            "timeout": 90,
            "retry_attempts": 2,
            "parameters": {
                "encryption_methods": ["AES", "TKIP", "CCMP"],
                "authentication_methods": ["PSK", "EAP", "RADIUS"],
                "key_management": ["WPA2-PSK", "WPA3-SAE", "WPA2-EAP"]
            }
        },
        "performance_test": {
            "enabled": True,
            "priority": "medium",
            "timeout": 180,
            "retry_attempts": 1,
            "parameters": {
                "test_duration": 60,  # seconds
                "packet_sizes": [64, 128, 256, 512, 1024, 1500],
                "traffic_types": ["TCP", "UDP", "ICMP"],
                "load_levels": ["low", "medium", "high"]
            }
        }
    }
    
    # Automation Configuration
    AUTOMATION = {
        "web_automation": {
            "enabled": True,
            "browser": "chrome",
            "headless": True,
            "timeout": 30,
            "retry_attempts": 3,
            "screenshot_on_failure": True,
            "video_recording": False
        },
        "hardware_control": {
            "enabled": True,
            "rf_analyzer": {
                "enabled": True,
                "device_type": "spectrum_analyzer",
                "frequency_range": [2400, 6000],  # MHz
                "sensitivity": -90,  # dBm
                "resolution_bandwidth": 1  # MHz
            },
            "power_meter": {
                "enabled": True,
                "device_type": "power_meter",
                "measurement_range": [-40, 30],  # dBm
                "accuracy": 0.5  # dB
            }
        }
    }
    
    # Validation Configuration
    VALIDATION = {
        "consensus_threshold": 0.75,  # Minimum consensus ratio
        "confidence_threshold": 0.8,  # Minimum confidence level
        "minimum_models": 2,  # Minimum number of AI models required
        "validation_timeout": 60,  # seconds
        "retry_attempts": 2
    }
    
    # Reporting Configuration
    REPORTING = {
        "output_formats": ["json", "html", "pdf", "csv"],
        "save_screenshots": True,
        "save_logs": True,
        "email_notifications": {
            "enabled": False,
            "smtp_server": "smtp.gmail.com",
            "smtp_port": 587,
            "recipients": []
        },
        "webhook_notifications": {
            "enabled": False,
            "webhook_url": "",
            "events": ["test_start", "test_complete", "test_failure"]
        }
    }
    
    # Logging Configuration
    LOGGING = {
        "level": "INFO",
        "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        "file_logging": True,
        "console_logging": True,
        "log_file": "meshrider.log",
        "max_file_size": 10 * 1024 * 1024,  # 10MB
        "backup_count": 5
    }
    
    # Performance Configuration
    PERFORMANCE = {
        "max_concurrent_tests": 5,
        "max_concurrent_devices": 10,
        "test_queue_size": 100,
        "memory_limit": 1024 * 1024 * 1024,  # 1GB
        "cpu_limit": 80,  # percentage
        "timeout_multiplier": 1.5
    }
    
    # Security Configuration
    SECURITY = {
        "encrypt_sensitive_data": True,
        "api_key_rotation": True,
        "session_timeout": 3600,  # 1 hour
        "max_login_attempts": 5,
        "password_policy": {
            "min_length": 8,
            "require_uppercase": True,
            "require_lowercase": True,
            "require_numbers": True,
            "require_special": True
        }
    }
    
    @classmethod
    def get_ai_models(cls) -> Dict[str, Dict[str, Any]]:
        """Get enabled AI models"""
        return {name: config for name, config in cls.AI_MODELS.items() 
                if config.get("enabled", False)}
    
    @classmethod
    def get_test_scenarios(cls) -> Dict[str, Dict[str, Any]]:
        """Get enabled test scenarios"""
        return {name: config for name, config in cls.TEST_SCENARIOS.items() 
                if config.get("enabled", False)}
    
    @classmethod
    def validate_config(cls) -> List[str]:
        """Validate configuration and return list of errors"""
        errors = []
        
        # Check AI model configuration
        enabled_models = cls.get_ai_models()
        if len(enabled_models) < cls.VALIDATION["minimum_models"]:
            errors.append(f"At least {cls.VALIDATION['minimum_models']} AI models must be enabled")
        
        # Check API keys
        for model_name, config in enabled_models.items():
            api_key_env = config.get("api_key_env")
            if api_key_env and not os.getenv(api_key_env):
                errors.append(f"API key environment variable {api_key_env} not set for {model_name}")
        
        # Check test scenarios
        enabled_scenarios = cls.get_test_scenarios()
        if not enabled_scenarios:
            errors.append("At least one test scenario must be enabled")
        
        # Check network ranges
        if not cls.DEVICE_DISCOVERY["network_ranges"]:
            errors.append("At least one network range must be specified for device discovery")
        
        return errors
    
    @classmethod
    def get_config_summary(cls) -> Dict[str, Any]:
        """Get a summary of the current configuration"""
        return {
            "ai_models": {
                "total": len(cls.AI_MODELS),
                "enabled": len(cls.get_ai_models())
            },
            "test_scenarios": {
                "total": len(cls.TEST_SCENARIOS),
                "enabled": len(cls.get_test_scenarios())
            },
            "device_discovery": {
                "network_ranges": len(cls.DEVICE_DISCOVERY["network_ranges"]),
                "device_types": len(cls.DEVICE_DISCOVERY["device_types"])
            },
            "automation": {
                "web_automation": cls.AUTOMATION["web_automation"]["enabled"],
                "hardware_control": cls.AUTOMATION["hardware_control"]["enabled"]
            },
            "validation": {
                "consensus_threshold": cls.VALIDATION["consensus_threshold"],
                "confidence_threshold": cls.VALIDATION["confidence_threshold"],
                "minimum_models": cls.VALIDATION["minimum_models"]
            }
        }

# Environment-specific configurations
class DevelopmentConfig(MeshRiderConfig):
    """Development environment configuration"""
    LOGGING = {
        **MeshRiderConfig.LOGGING,
        "level": "DEBUG",
        "console_logging": True
    }
    
    AUTOMATION = {
        **MeshRiderConfig.AUTOMATION,
        "web_automation": {
            **MeshRiderConfig.AUTOMATION["web_automation"],
            "headless": False,
            "screenshot_on_failure": True
        }
    }

class ProductionConfig(MeshRiderConfig):
    """Production environment configuration"""
    LOGGING = {
        **MeshRiderConfig.LOGGING,
        "level": "WARNING",
        "console_logging": False
    }
    
    AUTOMATION = {
        **MeshRiderConfig.AUTOMATION,
        "web_automation": {
            **MeshRiderConfig.AUTOMATION["web_automation"],
            "headless": True,
            "video_recording": True
        }
    }
    
    REPORTING = {
        **MeshRiderConfig.REPORTING,
        "email_notifications": {
            **MeshRiderConfig.REPORTING["email_notifications"],
            "enabled": True
        }
    }

# Configuration factory
def get_config(environment: str = "development") -> MeshRiderConfig:
    """Get configuration for specified environment"""
    configs = {
        "development": DevelopmentConfig,
        "production": ProductionConfig,
        "default": MeshRiderConfig
    }
    return configs.get(environment, MeshRiderConfig)

if __name__ == "__main__":
    # Test configuration
    config = get_config()
    
    print("🔧 MeshRider Configuration Test")
    print("=" * 40)
    
    # Validate configuration
    errors = config.validate_config()
    if errors:
        print("❌ Configuration errors found:")
        for error in errors:
            print(f"   • {error}")
    else:
        print("✅ Configuration is valid")
    
    # Print configuration summary
    summary = config.get_config_summary()
    print(f"\n📊 Configuration Summary:")
    print(f"   🤖 AI Models: {summary['ai_models']['enabled']}/{summary['ai_models']['total']} enabled")
    print(f"   🎯 Test Scenarios: {summary['test_scenarios']['enabled']}/{summary['test_scenarios']['total']} enabled")
    print(f"   📱 Device Discovery: {summary['device_discovery']['network_ranges']} network ranges")
    print(f"   🔧 Automation: Web={summary['automation']['web_automation']}, HW={summary['automation']['hardware_control']}")
    print(f"   ✅ Validation: Consensus={summary['validation']['consensus_threshold']}, Confidence={summary['validation']['confidence_threshold']}")
