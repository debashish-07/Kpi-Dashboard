@echo off
echo ===================================================
echo   AUTOMATED KPI DASHBOARD STARTUP
echo ===================================================

echo [1/4] Installing dependencies...
call npm install
pip install flask flask-cors pandas

echo [2/4] Generating Seed Data (if missing)...
if not exist "public/data/work_orders.csv" (
    node generateData.js
    echo Data generated.
) else (
    echo Data already exists.
)

echo [3/4] Starting Backend API Server...
start "KPI Backend API" /min cmd /c "python backend_api.py"
timeout /t 3 /nobreak >nul

echo [4/4] Starting Frontend Dashboard...
echo The dashboard will open in your default browser...
start "KPI Dashboard Frontend" cmd /c "npm run dev"

echo ===================================================
echo   SYSTEM IS LIVE AND RUNNING
echo ===================================================
echo   - Backend: http://localhost:5000/api/health
echo   - Frontend: http://localhost:5173
echo ===================================================
pause
