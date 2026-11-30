@echo off
title Home AI - Update
set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\webui\.venv
echo Stopping services...
call "%ROOT%\stop.bat"
echo Updating Open WebUI...
uv pip install --python "%VENV%\Scripts\python.exe" -U open-webui
echo Updating Ollama...
winget upgrade --id Ollama.Ollama --accept-package-agreements --accept-source-agreements
echo Done. Run start.bat to restart.
pause
