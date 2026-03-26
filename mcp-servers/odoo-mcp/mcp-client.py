"""
MCP Client - Generic client for calling MCP servers.

Usage:
    python mcp-client.py call -u http://localhost:8810 -t odoo_create_invoice -p '{"partner_name": "Test", "amount": 100}'
"""

import argparse
import json
import requests
import sys


def call_tool(url: str, tool: str, parameters: dict):
    """Call an MCP tool."""
    endpoint = url.rstrip('/')
    payload = {
        'tool': tool,
        'arguments': parameters
    }

    try:
        response = requests.post(endpoint, json=payload, timeout=30)
        response.raise_for_status()
        result = response.json()
        return result
    except requests.exceptions.ConnectionError:
        return {'error': f'Could not connect to MCP server at {endpoint}'}
    except requests.exceptions.Timeout:
        return {'error': 'Request timed out'}
    except Exception as e:
        return {'error': str(e)}


def main():
    parser = argparse.ArgumentParser(description='MCP Client')
    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # Call command
    call_parser = subparsers.add_parser('call', help='Call an MCP tool')
    call_parser.add_argument('-u', '--url', required=True, help='MCP server URL')
    call_parser.add_argument('-t', '--tool', required=True, help='Tool name')
    call_parser.add_argument('-p', '--parameters', required=True, help='Tool parameters (JSON)')

    args = parser.parse_args()

    if args.command == 'call':
        try:
            parameters = json.loads(args.parameters)
        except json.JSONDecodeError as e:
            print(f"Invalid JSON in parameters: {e}")
            sys.exit(1)

        result = call_tool(args.url, args.tool, parameters)

        # Print result
        print(json.dumps(result, indent=2))

        # Exit with error if result contains error
        if 'error' in result:
            sys.exit(1)
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
