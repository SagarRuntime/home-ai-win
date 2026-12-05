@echo off
setlocal
title Home AI - Install MCP Server
color 0A
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

:: Absolute path of THIS script's folder (mcp\)
set MCP_DIR=%~dp0
set MCP_DIR=%MCP_DIR:~0,-1%
set VENV=%MCP_DIR%\.venv

echo MCP_DIR: %MCP_DIR%
echo VENV:    %VENV%
echo.

:: Find uv
set UV_EXE=
for %%P in ("%LOCALAPPDATA%\Programs\uv\uv.exe" "%USERPROFILE%\.cargo\bin\uv.exe" "%LOCALAPPDATA%\uv\uv.exe") do (
    if exist "%%~P" set UV_EXE=%%~P
)
where uv >nul 2>&1 && set UV_EXE=uv
if "%UV_EXE%"=="" ( echo [ERROR] uv not found. & pause & exit /b 1 )
echo Using uv: %UV_EXE%
echo.

echo ============================================================
echo  Installing Home AI MCP Server - Full Access
echo ============================================================
echo.

echo [1/4] Creating Python venv at %VENV%...
if exist "%VENV%" rmdir /s /q "%VENV%"
"%UV_EXE%" venv --python 3.11 "%VENV%"
if %errorlevel% neq 0 ( echo [ERROR] venv failed. & pause & exit /b 1 )
echo        Done.

echo [2/4] Installing dependencies...
"%UV_EXE%" pip install --python "%VENV%\Scripts\python.exe" fastmcp paramiko requests psutil
if %errorlevel% neq 0 ( echo [ERROR] pip install failed. & pause & exit /b 1 )
echo        Done.

echo [3/4] Registering autostart task...
schtasks /delete /tn "HomeAI-MCP" /f >nul 2>&1
schtasks /create /tn "HomeAI-MCP" /tr "cmd /c \"%MCP_DIR%\start-mcp.bat\"" /sc onlogon /rl highest /f >nul
echo        Done.

echo [4/4] Adding firewall rule (LAN only, port 8765)...
netsh advfirewall firewall delete rule name="HomeAI MCP 8765" >nul 2>&1
netsh advfirewall firewall add rule name="HomeAI MCP 8765" dir=in action=allow protocol=TCP localport=8765 profile=private >nul
echo        Done.

echo.
echo ============================================================
echo  MCP Server installed. Starting now...
echo ============================================================
echo.
start "Home AI MCP Server" cmd /k "%MCP_DIR%\start-mcp.bat"
timeout /t 3 /nobreak >nul

echo  Test:    http://localhost:8765/sse
echo  Connect: Admin Panel -^> Settings -^> Tools -^> Add Tool Server
echo           URL: http://localhost:8765/sse
echo.
pause
