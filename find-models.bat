@echo off
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%
echo ============================================================
echo  Finding Ollama models location
echo ============================================================
echo.
echo [1] Checking OLLAMA_MODELS env var:
echo     %OLLAMA_MODELS%
echo.
echo [2] Checking common locations:
for %%P in (
    "%USERPROFILE%\.ollama\models"
    "%LOCALAPPDATA%\Ollama\models"
    "%LOCALAPPDATA%\Programs\Ollama\models"
    "C:\Users\sagar\.ollama\models"
    "C:\.ollama\models"
) do (
    if exist "%%~P" (
        echo     FOUND: %%~P
        dir "%%~P" /b /s 2>nul | find "manifest" | head
    ) else (
        echo     not found: %%~P
    )
)
echo.
echo [3] Searching C: for ollama manifests (may take a moment)...
dir /s /b "C:\*manifest*" 2>nul | findstr /i "ollama"
echo.
echo [4] Ollama API - list models:
curl -s http://127.0.0.1:11434/api/tags 2>nul || echo     Ollama not running
echo.
pause
