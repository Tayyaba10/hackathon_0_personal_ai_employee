#!/bin/bash
# Start Odoo MCP Server

cd "$(dirname "$0")"

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "Python3 is not installed or not in PATH"
    exit 1
fi

# Install dependencies
echo "Installing dependencies..."
pip3 install -r requirements.txt

# Start the server
echo "Starting Odoo MCP Server on port 8810..."
echo "Make sure Odoo is running: docker-compose up -d in ../odoo folder"
echo

python3 odoo_mcp_server.py --port 8810
