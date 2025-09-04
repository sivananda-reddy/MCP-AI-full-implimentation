"""
MCP Tool Registry for MeshRider Foundation

This module provides a registry for MCP (Model Context Protocol) tools
including browser automation, SSH, and RF validation tools.
"""

import logging
from typing import Dict, List, Any, Optional
import asyncio

logger = logging.getLogger(__name__)

class MCPTool:
    """Base class for MCP tools"""
    
    def __init__(self, name: str, tool_type: str):
        self.name = name
        self.tool_type = tool_type
        self.enabled = True
    
    async def execute(self, action: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the tool with given action and parameters"""
        logger.info(f"Executing {self.name} action '{action}' with parameters: {parameters}")
        return {"status": "success", "tool": self.name, "action": action, "result": "Tool executed successfully"}

class MCPToolRegistry:
    """Registry for MCP tools"""
    
    def __init__(self):
        self.tools: Dict[str, MCPTool] = {}
        self._register_default_tools()
    
    def _register_default_tools(self):
        """Register default MCP tools"""
        default_tools = [
            ("playwright", "browser_automation"),
            ("puppeteer", "browser_automation"),
            ("selenium", "browser_automation"),
            ("ssh_meshrider_001", "ssh_client"),
            ("ssh_meshrider_002", "ssh_client"),
            ("rf_validation", "hardware_control"),
            ("file_system", "file_operations"),
            ("database", "data_access"),
            ("api_client", "http_client")
        ]
        
        for tool_name, tool_type in default_tools:
            self.register_tool(tool_name, tool_type)
    
    def register_tool(self, tool_name: str, tool_type: str) -> None:
        """Register a new MCP tool"""
        tool = MCPTool(tool_name, tool_type)
        self.tools[tool_name] = tool
        logger.info(f"Registered MCP tool: {tool_name} ({tool_type})")
    
    def get_tool(self, tool_name: str) -> Optional[MCPTool]:
        """Get a tool by name"""
        return self.tools.get(tool_name)
    
    def list_tools(self) -> List[str]:
        """List all registered tools"""
        return list(self.tools.keys())
    
    def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific tool"""
        tool = self.get_tool(tool_name)
        if tool and tool.enabled:
            return asyncio.run(tool.execute(parameters))
        else:
            return {"status": "error", "message": f"Tool {tool_name} not found or disabled"}
    
    def enable_tool(self, tool_name: str) -> bool:
        """Enable a tool"""
        tool = self.get_tool(tool_name)
        if tool:
            tool.enabled = True
            logger.info(f"Enabled tool: {tool_name}")
            return True
        return False
    
    def disable_tool(self, tool_name: str) -> bool:
        """Disable a tool"""
        tool = self.get_tool(tool_name)
        if tool:
            tool.enabled = False
            logger.info(f"Disabled tool: {tool_name}")
            return True
        return False

