@echo off
setlocal enabledelayedexpansion
title Home AI - Starting...
color 0A

set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\webui\.venv
set DATA=%ROOT%\webui\data
set SECRET_FILE=%ROOT%\webui\secret.key
set TMPDIR=%ROOT%\webui\tmp

if not exist "%DATA%"   mkdir "%DATA%"
if not exist "%TMPDIR%" mkdir "%TMPDIR%"

:: ---- Patch managed.py using a .py script (avoids bat backslash/escape issues) ----
set PATCH_PY=%ROOT%\webui\patch_tmp.py
(
echo import pathlib, sys
echo managed = pathlib.Path(r'%VENV%') / 'Lib' / 'site-packages' / 'open_webui' / 'utils' / 'machines' / 'managed.py'
echo tmpdir  = str^(pathlib.Path^(r'%TMPDIR%'^)^)
echo c = managed.read_text^(encoding='utf-8'^)
echo old = "mkdtemp^(prefix='open-webui-', dir='/tmp'^)"
echo new = f"mkdtemp^(prefix='open-webui-', dir=r'{tmpdir}'^)"
echo if tmpdir in c:
echo     print^('  /tmp already patched.'^); sys.exit^(0^)
echo if '/tmp' not in c:
echo     print^('  Pattern not found - not needed in this version.'^); sys.exit^(0^)
echo managed.write_text^(c.replace^(old, new^), encoding='utf-8'^)
echo print^('  Patched OK -^>', tmpdir^)
) > "%PATCH_PY%"
"%VENV%\Scripts\python.exe" "%PATCH_PY%"

:: ---- Ollama env ----
set OLLAMA_HOST=127.0.0.1:11434
set OLLAMA_KEEP_ALIVE=10m
set OLLAMA_MAX_LOADED_MODELS=1
set OLLAMA_NUM_PARALLEL=1
set OLLAMA_FLASH_ATTENTION=1
set OLLAMA_KV_CACHE_TYPE=q8_0
set OLLAMA_CONTEXT_LENGTH=8192

echo [1/4] Starting Ollama (GPU)...
tasklist /fi "imagename eq ollama.exe" 2>nul | find /i "ollama.exe" >nul
if %errorlevel% neq 0 (
    start /B "" ollama serve
    timeout /t 6 /nobreak >nul
    echo        Ollama started.
) else (
    echo        Ollama already running.
)

echo [2/4] Pulling models (skipped if already present)...
for %%M in (nomic-embed-text qwen3:14b qwen2.5-coder:14b gpt-oss:20b) do (
    echo        Checking %%M ...
    ollama show %%M >nul 2>&1
    if !errorlevel! neq 0 (
        echo        Pulling %%M ...
        ollama pull %%M
    ) else (
        echo        %%M already present.
    )
)

echo [3/4] Reading secret key...
if not exist "%SECRET_FILE%" (
    powershell -NoProfile -Command "$k=-join((48..57+97..102)|Get-Random -Count 48|%%{[char]$_});Set-Content '%SECRET_FILE%' $k"
)
set /p SECRET=<"%SECRET_FILE%"

echo [4/4] Starting Open WebUI on port 81...
set DATA_DIR=%DATA%
set WEBUI_SECRET_KEY=%SECRET%
set WEBUI_NAME=Home AI
set OLLAMA_BASE_URL=http://127.0.0.1:11434
set RAG_EMBEDDING_ENGINE=ollama
set RAG_EMBEDDING_MODEL=nomic-embed-text
set ENABLE_RAG_WEB_SEARCH=true
set RAG_WEB_SEARCH_ENGINE=duckduckgo
set USE_CUDA_DOCKER=false
set CORS_ALLOW_ORIGIN=http://localhost:81

if exist "%ROOT%\webui\signup.off" (
    set ENABLE_SIGNUP=false
) else (
    set ENABLE_SIGNUP=true
)

echo.
echo ============================================================
echo  Home AI is running at http://localhost:81
echo  Press Ctrl+C to stop.
echo ============================================================
echo.
"%VENV%\Scripts\open-webui.exe" serve --host 0.0.0.0 --port 81
