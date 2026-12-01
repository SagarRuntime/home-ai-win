@echo off
setlocal
title Move Ollama Models to F Drive
color 0A
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

set SRC=%USERPROFILE%\.ollama
set DST=F:\ollama-models

echo ============================================================
echo  Move Ollama Models: C: -> F:\ollama-models
echo ============================================================
echo.
echo Source: %SRC%
echo Dest:   %DST%
echo.
echo This will:
echo  1. Stop Ollama
echo  2. Copy models to F:\ollama-models (~35 GB, takes a few minutes)
echo  3. Set OLLAMA_MODELS env var permanently to F drive
echo  4. Delete old models from C drive
echo  5. Restart Ollama
echo.
set /p CONFIRM=Type YES to continue: 
if /i not "%CONFIRM%"=="YES" ( echo Cancelled. & pause & exit /b 0 )

echo.
echo [1/5] Stopping Ollama...
taskkill /f /im ollama.exe >nul 2>&1
taskkill /f /im "ollama app.exe" >nul 2>&1
timeout /t 3 /nobreak >nul
echo        Done.

echo [2/5] Copying models to F:\ollama-models...
if not exist "%DST%" mkdir "%DST%"
xcopy /E /I /H /Y "%SRC%" "%DST%"
if %errorlevel% neq 0 (
    echo [ERROR] Copy failed. Check F: drive has enough space.
    pause & exit /b 1
)
echo        Copy complete.

echo [3/5] Setting OLLAMA_MODELS permanently to F:\ollama-models\models...
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_MODELS /t REG_SZ /d "F:\ollama-models\models" /f >nul
set OLLAMA_MODELS=F:\ollama-models\models
echo        Done.

echo [4/5] Verifying models on F drive...
if exist "%DST%\models\manifests" (
    echo        Models found at %DST%\models\manifests
    dir "%DST%\models\manifests" /b 2>nul
) else (
    echo [WARNING] Models folder not found at expected path.
    echo        Listing %DST%:
    dir "%DST%" /b
)

echo [5/5] Deleting old models from C drive...
if exist "%SRC%\models" (
    rmdir /s /q "%SRC%\models"
    echo        Deleted %SRC%\models
) else (
    echo        Nothing to delete at %SRC%\models
)

echo.
echo ============================================================
echo  Done! Models moved to F:\ollama-models
echo  Run: start.bat to restart Home AI
echo ============================================================
pause
