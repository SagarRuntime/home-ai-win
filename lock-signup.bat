@echo off
set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
echo. > "%ROOT%\webui\signup.off"
echo Sign-up disabled. Restart start.bat for it to take effect.
echo Add users via Admin Panel ^> Users in the web UI.
pause
