@echo off
set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
set TS=%date:~10,4%%date:~4,2%%date:~7,2%-%time:~0,2%%time:~3,2%
set TS=%TS: =0%
set OUT=%ROOT%\backups\openwebui-%TS%.zip
mkdir "%ROOT%\backups" >nul 2>&1
echo Backing up to %OUT% ...
powershell -NoProfile -Command "Compress-Archive -Path '%ROOT%\webui\data\*' -DestinationPath '%OUT%'"
echo Done.
pause
