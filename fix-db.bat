@echo off
setlocal
title Fix DB - Reset for version downgrade
color 0A
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
set DATA=%ROOT%\webui\data

echo ============================================================
echo  Fix DB - Reset database for Open WebUI 0.4.8
echo ============================================================
echo.
echo WARNING: This will delete your chat history and account.
echo Your models (already downloaded) will NOT be affected.
echo.
set /p CONFIRM=Type YES to continue: 
if /i not "%CONFIRM%"=="YES" ( echo Cancelled. & pause & exit /b 0 )

echo.
echo Backing up old database...
set BACKUP=%ROOT%\webui\data\webui_backup_%DATE:~10,4%%DATE:~4,2%%DATE:~7,2%.db
if exist "%DATA%\webui.db" (
    copy "%DATA%\webui.db" "%BACKUP%" >nul
    echo        Backed up to %BACKUP%
)

echo Deleting old database...
if exist "%DATA%\webui.db"     del /f "%DATA%\webui.db"
if exist "%DATA%\ollama.db"    del /f "%DATA%\ollama.db"
if exist "%DATA%\vector_db"    rmdir /s /q "%DATA%\vector_db"
if exist "%DATA%\cache"        rmdir /s /q "%DATA%\cache"
echo        Done.

echo.
echo ============================================================
echo  DB reset complete. Now run: start.bat
echo  Open: http://localhost:81
echo  Create your admin account again on first login.
echo ============================================================
pause
