@echo off
REM KPI System - Full Stack Startup Script (Windows)

title KPI Work Order System

echo ==========================================
echo KPI WORK ORDER SYSTEM - STARTUP
echo ==========================================
echo.

REM Check Python
echo Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)
echo Python found

REM Check Node.js
echo Checking Node.js...
node --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Node.js is not installed or not in PATH
    pause
    exit /b 1
)
echo Node.js found
echo.

REM Ensure virtual environment
set VENV_DIR=.venv
set VENV_PY=%VENV_DIR%\Scripts\python.exe
if not exist %VENV_DIR% (
    echo Creating virtual environment...
    python -m venv %VENV_DIR%
)

REM Install Python dependencies
echo Installing Python dependencies from requirements.txt...
%VENV_PY% -m pip install --upgrade pip >nul 2>&1
%VENV_PY% -m pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: Failed to install Python dependencies
    echo Attempting to install flask-cors separately...
    %VENV_PY% -m pip install flask-cors --force-reinstall
    if errorlevel 1 (
        echo ERROR: Failed to install dependencies
        pause
        exit /b 1
    )
)
echo Python dependencies installed
echo.

REM Install Node dependencies if needed
if not exist node_modules (
    echo Installing Node dependencies...
    npm install
    if errorlevel 1 (
        echo ERROR: Failed to install Node dependencies
        pause
        exit /b 1
    )
)
echo Node dependencies ready
echo.

echo ==========================================
echo STARTING SERVICES
echo ==========================================
echo.

REM Start backend in new window
echo Starting Backend API Server (port 5000)...
start "KPI Backend" cmd /k "%VENV_PY% backend_api.py"

REM Wait for backend to start
timeout /t 2 /nobreak

REM Start frontend in new window
echo Starting Frontend Development Server (port 5173)...
start "KPI Frontend" cmd /k "npm run dev"

echo.
echo Both services started!
echo.
echo Frontend:  http://localhost:5173
echo Backend:   http://localhost:5000/api
echo.
echo Press any key to close this window...
pause

REM Note: The service windows will continue running
