@echo off
setlocal enabledelayedexpansion
title Home AI - Installer
color 0A

echo ============================================================
echo  Home AI Installer - Windows 11, 16GB GPU, 8GB RAM
echo ============================================================
echo.

:: ---- Force System32 on PATH so setx/wmic/netsh always work ----
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%PATH%

:: ---- Check Admin ----
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Run this as Administrator.
    echo Right-click install.bat and choose "Run as administrator"
    pause & exit /b 1
)

:: ---- Set install root ----
set ROOT=%~dp0
set ROOT=%ROOT:~0,-1%
set VENV=%ROOT%\webui\.venv
set DATA=%ROOT%\webui\data
set SECRET_FILE=%ROOT%\webui\secret.key

echo [1/9] Checking NVIDIA driver...
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] nvidia-smi not found.
    echo Install the latest NVIDIA driver from https://www.nvidia.com/drivers
    echo Reboot, then rerun install.bat
    pause & exit /b 1
)
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
echo.

echo [2/9] Installing Ollama...
where ollama >nul 2>&1
if %errorlevel% neq 0 (
    winget install -e --id Ollama.Ollama --accept-package-agreements --accept-source-agreements
) else (
    echo        Ollama already installed, skipping.
)

echo [3/9] Installing uv (Python manager)...
where uv >nul 2>&1
if %errorlevel% neq 0 (
    winget install -e --id astral-sh.uv --accept-package-agreements --accept-source-agreements
) else (
    echo        uv already installed, skipping.
)

echo [4/9] Installing Tailscale...
where tailscale >nul 2>&1
if %errorlevel% neq 0 (
    winget install -e --id Tailscale.Tailscale --accept-package-agreements --accept-source-agreements
) else (
    echo        Tailscale already installed, skipping.
)

:: ---- Reload PATH from registry so newly installed tools are found ----
echo        Reloading PATH...
for /f "tokens=2*" %%A in ('reg query "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v Path 2^>nul') do set SYS_PATH=%%B
for /f "tokens=2*" %%A in ('reg query "HKCU\Environment" /v Path 2^>nul') do set USR_PATH=%%B
set PATH=%SystemRoot%\System32;%SystemRoot%\System32\Wbem;%SystemRoot%\System32\WindowsPowerShell\v1.0;%SYS_PATH%;%USR_PATH%

echo [5/9] Setting Ollama environment variables...
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_HOST             /t REG_SZ /d "127.0.0.1:11434" /f >nul
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_KEEP_ALIVE       /t REG_SZ /d "10m"             /f >nul
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_MAX_LOADED_MODELS /t REG_SZ /d "1"              /f >nul
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_NUM_PARALLEL     /t REG_SZ /d "1"               /f >nul
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_FLASH_ATTENTION  /t REG_SZ /d "1"               /f >nul
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_KV_CACHE_TYPE    /t REG_SZ /d "q8_0"            /f >nul
reg add "HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment" /v OLLAMA_CONTEXT_LENGTH   /t REG_SZ /d "8192"            /f >nul
:: Also set for current session
set OLLAMA_HOST=127.0.0.1:11434
set OLLAMA_KEEP_ALIVE=10m
set OLLAMA_MAX_LOADED_MODELS=1
set OLLAMA_NUM_PARALLEL=1
set OLLAMA_FLASH_ATTENTION=1
set OLLAMA_KV_CACHE_TYPE=q8_0
set OLLAMA_CONTEXT_LENGTH=8192
echo        Done.

echo [6/9] Setting pagefile to 16-24 GB on C: (needs reboot to apply)...
wmic computersystem set AutomaticManagedPagefile=False >nul 2>&1
wmic pagefileset delete >nul 2>&1
wmic pagefileset create name="C:\\pagefile.sys" >nul 2>&1
wmic pagefileset where name="C:\\pagefile.sys" set InitialSize=16384,MaximumSize=24576 >nul 2>&1
echo        Done.

echo [7/9] Creating Python 3.11 venv and installing Open WebUI...
echo        (Downloads ~6 GB including PyTorch - this will take a while)

:: Make sure data and venv parent dirs exist first
if not exist "%ROOT%\webui" mkdir "%ROOT%\webui"
if not exist "%DATA%"       mkdir "%DATA%"

:: Find uv.exe explicitly in case PATH not refreshed yet
set UV_EXE=
for %%P in ("%LOCALAPPDATA%\Programs\uv\uv.exe" "%USERPROFILE%\.cargo\bin\uv.exe" "%LOCALAPPDATA%\uv\uv.exe") do (
    if exist "%%~P" set UV_EXE=%%~P
)
where uv >nul 2>&1 && set UV_EXE=uv

if "%UV_EXE%"=="" (
    echo [ERROR] uv not found. Close this window, reopen as Admin, and rerun install.bat
    pause & exit /b 1
)
echo        Using uv: %UV_EXE%

if not exist "%VENV%" (
    "%UV_EXE%" venv --python 3.11 "%VENV%"
    if %errorlevel% neq 0 (
        echo [ERROR] venv creation failed.
        echo Make sure Python 3.11 is available. uv will download it automatically.
        echo Try running manually:  uv venv --python 3.11 "%VENV%"
        pause & exit /b 1
    )
) else (
    echo        venv already exists, skipping.
)

"%UV_EXE%" pip install --python "%VENV%\Scripts\python.exe" open-webui
if %errorlevel% neq 0 ( echo [ERROR] open-webui install failed. & pause & exit /b 1 )

echo [8/9] Generating secret key...
if not exist "%SECRET_FILE%" (
    powershell -NoProfile -Command "$k=-join((48..57+97..102)|Get-Random -Count 48|%%{[char]$_});Set-Content '%SECRET_FILE%' $k"
)

echo [9/9] Registering autostart task and firewall rule...
schtasks /query /tn "HomeAI-WebUI" >nul 2>&1
if %errorlevel% neq 0 (
    schtasks /create /tn "HomeAI-WebUI" /tr "cmd /c \"%ROOT%\start.bat\"" /sc onlogon /rl highest /f >nul
    echo        Autostart task registered.
) else (
    echo        Autostart task already exists.
)
netsh advfirewall firewall show rule name="HomeAI WebUI 3000" >nul 2>&1
if %errorlevel% neq 0 (
    netsh advfirewall firewall add rule name="HomeAI WebUI 3000" dir=in action=allow protocol=TCP localport=3000 profile=private >nul
    echo        Firewall rule added.
)
powercfg /change standby-timeout-ac 0 >nul

echo.
echo ============================================================
echo  INSTALL COMPLETE
echo ============================================================
echo.
echo  NEXT STEPS:
echo  1. Run:  start.bat          (starts Ollama + pulls models + starts WebUI)
echo  2. Open: http://localhost:3000
echo  3. Create your admin account (first account = admin)
echo  4. Run:  lock-signup.bat    (disables open sign-up)
echo  5. Remote: run tailscale.bat on this PC and other devices
echo.
echo  NOTE: Reboot recommended so pagefile and PATH changes take full effect.
echo ============================================================
pause
