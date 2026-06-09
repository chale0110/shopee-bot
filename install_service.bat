@echo off
REM Shopee Bot — NSSM Service Installer
REM Run as Administrator

set SERVICE_NAME=ShopeeBot
set PYTHON_PATH=C:\Users\ChaleChen\AppData\Local\Programs\Python\Python311\python.exe
set SCRIPT_PATH=%~dp0main.py

echo Installing %SERVICE_NAME% as Windows Service...

REM Install NSSM if not present
where nssm >nul 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo NSSM not found. Downloading...
    powershell -Command "Invoke-WebRequest -Uri 'https://nssm.cc/release/nssm-2.24.zip' -OutFile '%TEMP%\nssm.zip'"
    powershell -Command "Expand-Archive '%TEMP%\nssm.zip' -DestinationPath '%TEMP%\nssm' -Force"
    copy "%TEMP%\nssm\nssm-2.24\win64\nssm.exe" "%WINDIR%\System32\nssm.exe"
    echo NSSM installed.
)

REM Remove existing service if present
nssm stop %SERVICE_NAME% >nul 2>&1
nssm remove %SERVICE_NAME% confirm >nul 2>&1

REM Install service
nssm install %SERVICE_NAME% "%PYTHON_PATH%" "%SCRIPT_PATH%"
nssm set %SERVICE_NAME% AppDirectory "%~dp0"
nssm set %SERVICE_NAME% DisplayName "Shopee Bot"
nssm set %SERVICE_NAME% Description "24h Shopee Automation Bot"
nssm set %SERVICE_NAME% Start SERVICE_AUTO_START
nssm set %SERVICE_NAME% AppStdout "%~dp0logs\service_stdout.log"
nssm set %SERVICE_NAME% AppStderr "%~dp0logs\service_stderr.log"
nssm set %SERVICE_NAME% AppRotateFiles 1
nssm set %SERVICE_NAME% AppRotateOnline 1
nssm set %SERVICE_NAME% AppRotateSeconds 86400
nssm set %SERVICE_NAME% AppRotateBytes 10485760

REM Start service
nssm start %SERVICE_NAME%

echo.
echo Service installed and started!
echo Check status: nssm status %SERVICE_NAME%
echo View logs:   logs\service_stdout.log
pause
