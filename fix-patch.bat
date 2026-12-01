@echo off
:: Restores managed.py from pip cache and applies a clean /tmp patch
set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\webui\.venv
set MANAGED_PY=%VENV%\Lib\site-packages\open_webui\utils\machines\managed.py
set TMPDIR=%ROOT%\webui\tmp

if not exist "%TMPDIR%" mkdir "%TMPDIR%"

echo Restoring managed.py from package...
"%VENV%\Scripts\python.exe" -c "import importlib.util,shutil,pathlib; spec=importlib.util.find_spec('open_webui'); src=pathlib.Path(spec.origin).parent/'utils'/'machines'/'managed.py'; print('Found:',src)"

echo Applying clean /tmp patch...
"%VENV%\Scripts\python.exe" -c ^
"import pathlib; ^
f=pathlib.Path(r'%MANAGED_PY%'); ^
c=f.read_text(encoding='utf-8'); ^
td=r'%TMPDIR%'.replace('\\\\','\\\\\\\\'); ^
old=\"mkdtemp(prefix='open-webui-', dir='/tmp')\"; ^
new=\"mkdtemp(prefix='open-webui-', dir=r'%TMPDIR%')\"; ^
print('Pattern found:',old in c); ^
f.write_text(c.replace(old,new),encoding='utf-8'); ^
print('Patched OK')"
echo Done. Now run start.bat
pause
