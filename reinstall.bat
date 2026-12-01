@echo off
setlocal
title Home AI - Reinstall
color 0A
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\webui\.venv
set TMPDIR=%ROOT%\webui\tmp

:: ---- Find uv ----
set UV_EXE=uv
for %%P in ("%LOCALAPPDATA%\Programs\uv\uv.exe" "%USERPROFILE%\.cargo\bin\uv.exe" "%LOCALAPPDATA%\uv\uv.exe") do (
    if exist "%%~P" set UV_EXE=%%~P
)

echo [1/4] Stopping any running Open WebUI...
taskkill /f /im open-webui.exe >nul 2>&1
timeout /t 2 /nobreak >nul

echo [2/4] Removing old venv...
if exist "%VENV%" (
    rmdir /s /q "%VENV%"
    echo        Removed.
)

echo [3/4] Installing Open WebUI 0.4.8 (stable, no aggressive builtin tools)...
"%UV_EXE%" venv --python 3.11 "%VENV%"
if %errorlevel% neq 0 ( echo [ERROR] venv creation failed. & pause & exit /b 1 )
"%UV_EXE%" pip install --python "%VENV%\Scripts\python.exe" "open-webui==0.4.8"
if %errorlevel% neq 0 (
    echo        0.4.8 not available, trying 0.5.0...
    "%UV_EXE%" pip install --python "%VENV%\Scripts\python.exe" "open-webui==0.5.0"
)
if %errorlevel% neq 0 ( echo [ERROR] install failed. & pause & exit /b 1 )

echo [4/4] Patching managed.py...
if not exist "%TMPDIR%" mkdir "%TMPDIR%"
"%VENV%\Scripts\python.exe" "%ROOT%\patch_tmp.py" "%VENV%" "%TMPDIR%"

echo.
echo ============================================================
echo  Done. Run: start.bat
echo  Open:  http://localhost:81
echo ============================================================
pause
