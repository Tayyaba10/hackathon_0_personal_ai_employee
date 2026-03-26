#!/bin/bash
# Stop Email MCP Server

echo "Stopping Email MCP Server..."

# Find and kill the process on port 8809
if command -v lsof &> /dev/null; then
    PID=$(lsof -ti:8809)
    if [ -n "$PID" ]; then
        kill $PID
        echo "✓ Server stopped (PID: $PID)"
    else
        echo "⚠ No server running on port 8809"
    fi
else
    # Fallback: try to kill python processes with email_mcp_server
    pkill -f email_mcp_server.py
    echo "✓ Attempted to stop server"
fi
