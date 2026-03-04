@echo off
setlocal

REM One-click launcher for Polymarket web dashboard
cd /d "%~dp0web"

set "PY_CMD="
where py >nul 2>nul
if %errorlevel%==0 (
    set "PY_CMD=py"
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        set "PY_CMD=python"
    ) else (
        echo [ERROR] Python not found. Please install Python or add it to PATH.
        pause
        exit /b 1
    )
)

echo Starting Polymarket Web UI...
start "" cmd /c "timeout /t 2 >nul && start http://localhost:5000"
%PY_CMD% app.py

endlocal
