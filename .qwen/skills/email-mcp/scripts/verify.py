#!/usr/bin/env python3
"""
Verify Email MCP Server is running

Usage:
    python verify.py
    python verify.py --port 8809
"""

import argparse
import requests
import sys


def verify(port: int = 8809) -> bool:
    """Check if Email MCP server is running."""
    url = f"http://localhost:{port}/health"
    
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Email MCP server running on port {port}")
            print(f"  Status: {data.get('status', 'unknown')}")
            print(f"  Timestamp: {data.get('timestamp', 'unknown')}")
            return True
        else:
            print(f"✗ Unexpected response: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print(f"✗ Email MCP server not running on port {port}")
        return False
    except requests.exceptions.Timeout:
        print(f"✗ Connection timeout on port {port}")
        return False
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Verify Email MCP Server")
    parser.add_argument("--port", type=int, default=8809, help="Server port")
    args = parser.parse_args()
    
    success = verify(args.port)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
