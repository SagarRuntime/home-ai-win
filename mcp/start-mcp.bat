@echo off
setlocal
title Home AI - MCP Server
set ROOT=%~dp0..
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\mcp\.venv

echo Starting Home AI MCP Server on port 8765...
"%VENV%\Scripts\python.exe" "%ROOT%\mcp\mcp_server.py"
