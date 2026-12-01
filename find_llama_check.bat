@echo off
set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\webui\.venv

echo Searching for llama-server check in Open WebUI package...
"%VENV%\Scripts\python.exe" -c "
import pathlib
venv = pathlib.Path(r'%VENV%')
base = venv / 'Lib' / 'site-packages' / 'open_webui'
found = []
for f in base.rglob('*.py'):
    try:
        c = f.read_text(encoding='utf-8', errors='ignore')
        if 'llama-server' in c:
            # show file and matching lines
            for i,line in enumerate(c.splitlines(),1):
                if 'llama-server' in line:
                    print(f'{f.relative_to(base)}:{i}: {line.strip()}')
    except: pass
"
pause
