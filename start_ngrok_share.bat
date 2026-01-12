@echo off
REM ============================================================
REM Automated Ngrok Sharing Script
REM Starts web server + ngrok tunnel in one click
REM ============================================================

cd /d "C:\Users\DEBASHISH ROUT L\OneDrive\Desktop\KPI work order"

echo.
echo ============================================================
echo   KPI DASHBOARD - AUTOMATED NGROK SHARING
echo ============================================================
echo.
echo Starting web server and ngrok tunnel...
echo.

REM Check if ngrok exists
if not exist "%USERPROFILE%\Desktop\ngrok.exe" (
    echo ERROR: ngrok.exe not found on Desktop!
    echo.
    echo Please download and extract ngrok first:
    echo   1. Go to: https://ngrok.com/download
    echo   2. Extract ngrok.exe to Desktop
    echo   3. Sign up and get auth token from dashboard
    echo   4. Run: cd Desktop
    echo   5. Run: .\ngrok.exe config add-authtoken YOUR_TOKEN
    echo.
    pause
    exit /b 1
)

REM Start Python web server in background
echo [1/2] Starting KPI web server...
start "KPI Web Server" cmd /k ".\.venv\Scripts\python share_reports.py"
timeout /t 3 /nobreak

REM Start ngrok tunnel
echo [2/2] Starting ngrok tunnel...
start "Ngrok Tunnel" cmd /k "cd %USERPROFILE%\Desktop && .\ngrok.exe http 8000"

echo.
echo ============================================================
echo   SETUP COMPLETE!
echo ============================================================
echo.
echo Both windows opened:
echo   - Window 1: KPI Web Server (port 8000)
echo   - Window 2: Ngrok Tunnel (shows public URL)
echo.
echo Look for URL in ngrok window like:
echo   https://abc123.ngrok-free.app
echo.
echo Share this URL with friends - works worldwide!
echo.
echo ============================================================
echo.
pause
