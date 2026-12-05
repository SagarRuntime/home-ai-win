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

:: ---- Patch managed.py /tmp ----
echo        Patching Open WebUI /tmp reference...
"%VENV%\Scripts\python.exe" "%ROOT%\patch_tmp.py" "%VENV%" "%TMPDIR%"

:: ---- Ollama model path on F drive ----
set OLLAMA_MODELS=F:\ollama-models\models

:: ---- Ollama env ----
set OLLAMA_HOST=127.0.0.1:11434
set OLLAMA_KEEP_ALIVE=10m
set OLLAMA_MAX_LOADED_MODELS=1
set OLLAMA_NUM_PARALLEL=1
set OLLAMA_FLASH_ATTENTION=1
set OLLAMA_KV_CACHE_TYPE=q8_0
set OLLAMA_CONTEXT_LENGTH=8192

:: ---- Tell Open WebUI to use Ollama only, disable built-in llama.cpp server ----
set OLLAMA_BASE_URL=http://127.0.0.1:11434
set ENABLE_OLLAMA_API=true
set ENABLE_OPENAI_API=false
set ENABLE_LOCAL_MODELS=false
set WEBUI_BACKEND=ollama

:: Disable Open WebUI's own model management / llama-server
set ENABLE_MODEL_FILTER=false
set BYPASS_MODEL_ACCESS_CONTROL=true

echo [0/4] Starting MCP Server (port 8765)...
set MCP_VENV=%ROOT%\mcp\.venv
if exist "%MCP_VENV%\Scripts\python.exe" (
    tasklist /fi "windowtitle eq Home AI - MCP*" 2>nul | find /i "cmd.exe" >nul
    if !errorlevel! neq 0 (
        start "Home AI - MCP Server" /B "%MCP_VENV%\Scripts\python.exe" "%ROOT%\mcp\mcp_server.py"
        echo        MCP Server started on http://localhost:8765/mcp
    ) else (
        echo        MCP Server already running.
    )
) else (
    echo        MCP not installed. Run mcp\install-mcp.bat first.
)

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
set RAG_EMBEDDING_ENGINE=ollama
set RAG_EMBEDDING_MODEL=nomic-embed-text
set ENABLE_RAG_WEB_SEARCH=true
set RAG_WEB_SEARCH_ENGINE=duckduckgo
set USE_CUDA_DOCKER=false
set CORS_ALLOW_ORIGIN=http://localhost:81
set ENABLE_TOOLS=false
set ENABLE_COMMUNITY_SHARING=false
set WEBUI_BUILTIN_TOOLS_ENABLED=false
set TOOL_SERVER_CONNECTIONS=[]
set DEFAULT_USER_ROLE=user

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
:: Change to neutral dir so Open WebUI does not search relative paths for llama-server
cd /d "%TEMP%"
"%VENV%\Scripts\open-webui.exe" serve --host 0.0.0.0 --port 81
