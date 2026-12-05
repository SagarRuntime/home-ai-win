@echo off
setlocal
title Home AI - MCP Server (Full Access)
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

:: Get absolute path of this script's folder
set MCP_DIR=%~dp0
set MCP_DIR=%MCP_DIR:~0,-1%
set ROOT=%MCP_DIR%\..
set VENV=%MCP_DIR%\.venv

echo MCP Dir: %MCP_DIR%
echo Venv:    %VENV%
echo.

if not exist "%VENV%\Scripts\python.exe" (
    echo [ERROR] MCP venv not found at %VENV%
    echo Run install-mcp.bat first.
    pause
    exit /b 1
)

echo Starting Home AI MCP Server on http://0.0.0.0:8765/mcp
"%VENV%\Scripts\python.exe" "%MCP_DIR%\mcp_server.py"
pause
