@echo off
setlocal

REM One-click stop script for Polymarket web dashboard (port 5000)
echo Stopping Polymarket Web UI on port 5000...

for /f "tokens=5" %%a in ('netstat -ano ^| findstr :5000 ^| findstr LISTENING') do (
    echo Found process PID %%a on port 5000, stopping...
    taskkill /PID %%a /F >nul 2>nul
)

REM Fallback: stop python processes that may still hold the app
taskkill /IM python.exe /F >nul 2>nul
taskkill /IM py.exe /F >nul 2>nul

echo Done. Web UI should be stopped.
pause
endlocal
