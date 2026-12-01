@echo off
setlocal enabledelayedexpansion
title Setup Ollama Models on F Drive
color 0A
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

echo ============================================================
echo  Setup Ollama Models on F:\ollama-models
echo ============================================================
echo.

echo [1/3] Setting model path to F drive...
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_MODELS /t REG_SZ /d "F:\ollama-models\models" /f >nul
set OLLAMA_MODELS=F:\ollama-models\models
mkdir "%OLLAMA_MODELS%" >nul 2>&1
echo        OLLAMA_MODELS = %OLLAMA_MODELS%

echo [2/3] Starting Ollama...
taskkill /f /im ollama.exe >nul 2>&1
timeout /t 2 /nobreak >nul
start /B "" ollama serve
timeout /t 6 /nobreak >nul
echo        Ollama started.

echo [3/3] Downloading models to F drive...
echo        (This will take a while - ~35 GB total)
echo.
for %%M in (nomic-embed-text qwen3:14b qwen2.5-coder:14b gpt-oss:20b) do (
    echo -------------------------------------------------------
    echo  Pulling %%M ...
    echo -------------------------------------------------------
    ollama pull %%M
    if !errorlevel! neq 0 (
        echo [WARNING] Failed to pull %%M - skipping
    ) else (
        echo  Done: %%M
    )
    echo.
)

echo.
echo [Done] Verifying models...
ollama list

echo.
echo ============================================================
echo  All models downloaded to F:\ollama-models\models
echo  Run: start.bat to launch Home AI
echo ============================================================
pause
