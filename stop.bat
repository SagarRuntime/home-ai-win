@echo off
title Home AI - Stopping
echo Stopping Open WebUI...
taskkill /f /im open-webui.exe >nul 2>&1
taskkill /f /fi "windowtitle eq Home AI*" >nul 2>&1
echo Stopping Ollama...
taskkill /f /im ollama.exe >nul 2>&1
echo Done.
pause
