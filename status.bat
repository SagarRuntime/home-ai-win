@echo off
title Home AI - Status
echo ============================================================
echo  Home AI Status
echo ============================================================
echo.
echo [GPU]
nvidia-smi --query-gpu=name,memory.total,memory.used,utilization.gpu --format=csv,noheader
echo.
echo [Ollama process]
tasklist /fi "imagename eq ollama.exe" 2>nul | find /i "ollama.exe" >nul && echo   Running || echo   NOT running
echo.
echo [Loaded models]
ollama ps
echo.
echo [Open WebUI process]
tasklist /fi "imagename eq open-webui.exe" 2>nul | find /i "open-webui.exe" >nul && echo   Running || echo   NOT running
echo.
echo [Tailscale]
tailscale status 2>nul || echo   Not connected
echo.
pause
