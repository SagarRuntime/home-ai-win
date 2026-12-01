@echo off
set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\webui\.venv
echo Searching for llama-server references...
"%VENV%\Scripts\python.exe" "%ROOT%\find_llama_check.py" "%VENV%"
pause
