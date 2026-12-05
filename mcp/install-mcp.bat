@echo off
setlocal
title Home AI - Install MCP Server
color 0A
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

set ROOT=%~dp0..
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\mcp\.venv

:: Find uv
set UV_EXE=uv
for %%P in ("%LOCALAPPDATA%\Programs\uv\uv.exe" "%USERPROFILE%\.cargo\bin\uv.exe" "%LOCALAPPDATA%\uv\uv.exe") do (
    if exist "%%~P" set UV_EXE=%%~P
)

echo ============================================================
echo  Installing Home AI MCP Server
echo ============================================================
echo.

echo [1/3] Creating Python venv for MCP...
if not exist "%VENV%" (
    "%UV_EXE%" venv --python 3.11 "%VENV%"
    if %errorlevel% neq 0 ( echo [ERROR] venv failed. & pause & exit /b 1 )
)

echo [2/3] Installing MCP dependencies...
"%UV_EXE%" pip install --python "%VENV%\Scripts\python.exe" fastmcp paramiko requests

echo [3/3] Registering MCP autostart task...
schtasks /query /tn "HomeAI-MCP" >nul 2>&1
if %errorlevel% neq 0 (
    schtasks /create /tn "HomeAI-MCP" /tr "cmd /c \"%ROOT%\mcp\start-mcp.bat\"" /sc onlogon /rl highest /f >nul
    echo        Autostart task registered.
)

:: Firewall rule for MCP port 8765 (LAN only)
netsh advfirewall firewall show rule name="HomeAI MCP 8765" >nul 2>&1
if %errorlevel% neq 0 (
    netsh advfirewall firewall add rule name="HomeAI MCP 8765" dir=in action=allow protocol=TCP localport=8765 profile=private >nul
    echo        Firewall rule added for port 8765.
)

echo.
echo ============================================================
echo  MCP Server installed.
echo  Run: mcp\start-mcp.bat to start
echo  URL: http://localhost:8765/mcp
echo ============================================================
pause
