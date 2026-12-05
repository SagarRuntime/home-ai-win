@echo off
setlocal
title Home AI - MCP Server (Full Access)
set ROOT=%~dp0..
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\mcp\.venv
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%PATH%

echo Starting Home AI MCP Server on http://0.0.0.0:8765/mcp
"%VENV%\Scripts\python.exe" "%ROOT%\mcp\mcp_server.py"
