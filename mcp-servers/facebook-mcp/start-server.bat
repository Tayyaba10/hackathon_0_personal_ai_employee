@echo off
REM Start Facebook/Instagram MCP Server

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
echo Starting Facebook/Instagram MCP Server on port 8811...
echo.
echo Before starting, ensure you have set these environment variables:
echo   FACEBOOK_ACCESS_TOKEN=your_token
echo   FACEBOOK_PAGE_ID=your_page_id
echo   INSTAGRAM_BUSINESS_ACCOUNT_ID=your_account_id (optional)
echo.
echo To get a token, visit: https://developers.facebook.com/tools/explorer
echo.

python facebook_mcp_server.py --port 8811

pause
