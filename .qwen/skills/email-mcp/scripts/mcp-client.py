#!/usr/bin/env python3
"""
MCP Client for Email MCP Server

Usage:
    python mcp-client.py call -u http://localhost:8809 -t email_send -p '{"to": "test@example.com", "subject": "Test", "body": "Hello"}'
    python mcp-client.py tools -u http://localhost:8809
"""

import argparse
import json
import requests
from typing import Any, Dict, Optional


class MCPClient:
    """Client for interacting with MCP servers."""
    
    def __init__(self, base_url: str = "http://localhost:8809"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def list_tools(self) -> Dict[str, Any]:
        """List available tools from the MCP server."""
        response = self.session.get(f"{self.base_url}/tools")
        response.raise_for_status()
        return response.json()
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call a tool on the MCP server.
        
        Args:
            tool_name: Name of the tool to call
            arguments: Arguments to pass to the tool
            
        Returns:
            Tool execution result
        """
        payload = {
            "tool": tool_name,
            "arguments": arguments
        }
        response = self.session.post(
            f"{self.base_url}/call",
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        return response.json()
    
    def health_check(self) -> bool:
        """Check if the MCP server is running."""
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False


def main():
    parser = argparse.ArgumentParser(description="MCP Client for Email MCP")
    parser.add_argument("command", choices=["call", "tools", "health"],
                       help="Command to execute")
    parser.add_argument("-u", "--url", default="http://localhost:8809",
                       help="MCP server URL")
    parser.add_argument("-t", "--tool", help="Tool name to call")
    parser.add_argument("-p", "--params", help="JSON parameters for the tool")
    
    args = parser.parse_args()
    client = MCPClient(args.url)
    
    if args.command == "health":
        if client.health_check():
            print("✓ Email MCP server is running")
            return 0
        else:
            print("✗ Email MCP server is not responding")
            return 1
    
    elif args.command == "tools":
        try:
            tools = client.list_tools()
            print(json.dumps(tools, indent=2))
            return 0
        except Exception as e:
            print(f"Error listing tools: {e}")
            return 1
    
    elif args.command == "call":
        if not args.tool:
            print("Error: --tool (-t) is required for call command")
            return 1
        
        params = {}
        if args.params:
            try:
                params = json.loads(args.params)
            except json.JSONDecodeError as e:
                print(f"Error parsing JSON parameters: {e}")
                return 1
        
        try:
            result = client.call_tool(args.tool, params)
            print(json.dumps(result, indent=2))
            return 0
        except Exception as e:
            print(f"Error calling tool: {e}")
            return 1
    
    return 0


if __name__ == "__main__":
    exit(main())
