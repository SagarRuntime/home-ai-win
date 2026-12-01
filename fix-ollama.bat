@echo off
setlocal
title Fix Ollama - Reinstall
color 0A
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

echo ============================================================
echo  Fix Ollama - Download and run official installer
echo ============================================================
echo.

echo [1/3] Stopping Ollama...
taskkill /f /im ollama.exe >nul 2>&1
taskkill /f /im "ollama app.exe" >nul 2>&1
timeout /t 3 /nobreak >nul
echo        Done.

echo [2/3] Downloading official Ollama installer...
set INSTALLER=%TEMP%\OllamaSetup.exe
powershell -NoProfile -Command "Invoke-WebRequest -Uri 'https://ollama.com/download/OllamaSetup.exe' -OutFile '%INSTALLER%' -UseBasicParsing"
if not exist "%INSTALLER%" (
    echo [ERROR] Download failed. Check your internet connection.
    pause & exit /b 1
)
echo        Downloaded to %INSTALLER%

echo [3/3] Running Ollama installer...
echo        Click YES on the UAC prompt, then wait for install to finish.
start /wait "%INSTALLER%"

echo.
echo Verifying install...
set OLLAMA_LIB=%LOCALAPPDATA%\Programs\Ollama\lib\ollama
if exist "%OLLAMA_LIB%\llama-server.exe" (
    echo        SUCCESS: llama-server.exe found at:
    echo        %OLLAMA_LIB%\llama-server.exe
) else (
    echo        WARNING: llama-server.exe still not found at %OLLAMA_LIB%
    echo        Listing Ollama folder:
    dir "%LOCALAPPDATA%\Programs\Ollama\" 2>nul
    dir "%OLLAMA_LIB%\" 2>nul
)

echo.
echo ============================================================
echo  Done. Now run: start.bat
echo  Open: http://localhost:81
echo ============================================================
pause
