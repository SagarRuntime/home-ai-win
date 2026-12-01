@echo off
setlocal
title Home AI - Reinstall
color 0A
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\webui\.venv
set TMPDIR=%ROOT%\webui\tmp

:: ---- Find uv ----
set UV_EXE=uv
for %%P in ("%LOCALAPPDATA%\Programs\uv\uv.exe" "%USERPROFILE%\.cargo\bin\uv.exe" "%LOCALAPPDATA%\uv\uv.exe") do (
    if exist "%%~P" set UV_EXE=%%~P
)

echo [1/4] Stopping any running Open WebUI...
taskkill /f /im open-webui.exe >nul 2>&1
timeout /t 2 /nobreak >nul

echo [2/4] Removing old venv...
if exist "%VENV%" (
    rmdir /s /q "%VENV%"
    echo        Removed.
) else (
    echo        No venv found, skipping.
)

echo [3/4] Reinstalling Open WebUI (fresh)...
"%UV_EXE%" venv --python 3.11 "%VENV%"
if %errorlevel% neq 0 ( echo [ERROR] venv creation failed. & pause & exit /b 1 )
"%UV_EXE%" pip install --python "%VENV%\Scripts\python.exe" open-webui
if %errorlevel% neq 0 ( echo [ERROR] open-webui install failed. & pause & exit /b 1 )

echo [4/4] Patching managed.py /tmp -> Windows path...
if not exist "%TMPDIR%" mkdir "%TMPDIR%"

:: Write a small Python patch script to avoid any bat escape/backslash issues
set PATCH_PY=%ROOT%\webui\patch_tmp.py
(
echo import pathlib, sys
echo managed = pathlib.Path(r'%VENV%') / 'Lib' / 'site-packages' / 'open_webui' / 'utils' / 'machines' / 'managed.py'
echo tmpdir  = str^(pathlib.Path^(r'%TMPDIR%'^)^)
echo c = managed.read_text^(encoding='utf-8'^)
echo old = "mkdtemp^(prefix='open-webui-', dir='/tmp'^)"
echo new = f"mkdtemp^(prefix='open-webui-', dir=r'{tmpdir}'^)"
echo if '/tmp' not in c:
echo     print^('Pattern not found - not needed in this version'^)
echo     sys.exit^(0^)
echo managed.write_text^(c.replace^(old, new^), encoding='utf-8'^)
echo print^('Patched OK -^>', tmpdir^)
) > "%PATCH_PY%"

"%VENV%\Scripts\python.exe" "%PATCH_PY%"
if %errorlevel% neq 0 ( echo [ERROR] Patch failed. & pause & exit /b 1 )

echo.
echo ============================================================
echo  Reinstall complete. Now run:  start.bat
echo  Open: http://localhost:81
echo ============================================================
pause
