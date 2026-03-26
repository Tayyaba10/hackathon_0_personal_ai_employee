@echo off
REM Start Odoo MCP Server

cd /d "%~dp0"

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Python is not installed or not in PATH
    exit /b 1
)

REM Install dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Start the server
echo Starting Odoo MCP Server on port 8810...
echo Make sure Odoo is running: docker-compose up -d in ../odoo folder
echo.

python odoo_mcp_server.py --port 8810

pause
