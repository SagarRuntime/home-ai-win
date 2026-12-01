@echo off
setlocal
title Fix Ollama - Reinstall
color 0A
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

echo ============================================================
echo  Fixing Ollama - llama-server.exe missing
echo ============================================================
echo.

echo [1/3] Stopping Ollama...
taskkill /f /im ollama.exe >nul 2>&1
taskkill /f /im "ollama app.exe" >nul 2>&1
timeout /t 2 /nobreak >nul

echo [2/3] Reinstalling Ollama via winget...
winget uninstall --id Ollama.Ollama --accept-source-agreements >nul 2>&1
timeout /t 3 /nobreak >nul
winget install -e --id Ollama.Ollama --accept-package-agreements --accept-source-agreements

echo [3/3] Verifying llama-server.exe...
set OLLAMA_LIB=%LOCALAPPDATA%\Programs\Ollama\lib\ollama
if exist "%OLLAMA_LIB%\llama-server.exe" (
    echo        FOUND: %OLLAMA_LIB%\llama-server.exe
    echo        Ollama is correctly installed.
) else (
    echo        NOT FOUND at %OLLAMA_LIB%\llama-server.exe
    echo.
    echo        Trying manual download of Ollama installer...
    powershell -NoProfile -Command "Invoke-WebRequest -Uri 'https://ollama.com/download/OllamaSetup.exe' -OutFile '%TEMP%\OllamaSetup.exe'"
    echo        Running installer (follow the prompts)...
    start /wait "%TEMP%\OllamaSetup.exe"
)

echo.
echo Checking Ollama lib folder contents:
dir "%LOCALAPPDATA%\Programs\Ollama\lib\ollama\" 2>nul || echo   Folder not found

echo.
echo ============================================================
echo  Done. Now run: start.bat
echo ============================================================
pause
