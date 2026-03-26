#!/bin/bash
# Start Email MCP Server

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "Starting Email MCP Server on port 8809..."
echo "Press Ctrl+C to stop"
echo ""

# Check if authorized
if [ ! -f "token.json" ]; then
    echo "⚠ Not authorized. Running authorization..."
    python authorize.py
fi

# Start the server
python email_mcp_server.py --port 8809
