#!/bin/bash
# Start Facebook/Instagram MCP Server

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
echo "Starting Facebook/Instagram MCP Server on port 8811..."
echo
echo "Before starting, ensure you have set these environment variables:"
echo "  FACEBOOK_ACCESS_TOKEN=your_token"
echo "  FACEBOOK_PAGE_ID=your_page_id"
echo "  INSTAGRAM_BUSINESS_ACCOUNT_ID=your_account_id (optional)"
echo
echo "To get a token, visit: https://developers.facebook.com/tools/explorer"
echo

python3 facebook_mcp_server.py --port 8811
