Param(
    [int]$BackendPort = 5000,
    [int]$FrontendPort = 5173,
    [switch]$NoInstall,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $Root

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  KPI Dashboard - Auto Dev Start" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check venv
$PythonExe = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    Write-Error "Virtual environment not found. Run: python -m venv .venv"
}

# Install dependencies if not skipped
if (-not $NoInstall) {
    Write-Host "[1/4] Installing Node dependencies..." -ForegroundColor Cyan
    npm install
    Write-Host "[OK] Node dependencies installed" -ForegroundColor Green
    Write-Host ""
}

# Create output directories
Write-Host "[2/4] Creating output directories..." -ForegroundColor Cyan
@('reports', 'reports/ai_cost_logs', 'reports/test_logs', 'reports/powerbi_export', '.report_cache', '.delta_state') | ForEach-Object {
    New-Item -ItemType Directory -Path $_ -Force | Out-Null
}
Write-Host "[OK] Directories ready" -ForegroundColor Green
Write-Host ""

# Start backend
Write-Host "[3/4] Starting backend API (port $BackendPort)..." -ForegroundColor Cyan
$env:API_PORT = $BackendPort
$env:FLASK_DEBUG = "false"
$env:FRONTEND_ORIGINS = "http://localhost:$FrontendPort"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$Root'; `$env:API_PORT=$BackendPort; `$env:FLASK_DEBUG='false'; `$env:FRONTEND_ORIGINS='http://localhost:$FrontendPort'; & '$PythonExe' backend_api.py" -WindowStyle Normal
Start-Sleep -Seconds 3
Write-Host "[OK] Backend started" -ForegroundColor Green
Write-Host ""

# Start frontend
Write-Host "[4/4] Starting frontend (port $FrontendPort)..." -ForegroundColor Cyan
$env:VITE_API_URL = "http://localhost:$BackendPort/api"
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$Root'; `$env:VITE_API_URL='http://localhost:$BackendPort/api'; npm run dev" -WindowStyle Normal
Start-Sleep -Seconds 4
Write-Host "[OK] Frontend started" -ForegroundColor Green
Write-Host ""

# Open browser
if (-not $NoBrowser) {
    Write-Host "[+] Opening browser..." -ForegroundColor Cyan
    Start-Sleep -Seconds 2
    Start-Process "http://localhost:$FrontendPort"
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Development Environment Ready!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Frontend:  http://localhost:$FrontendPort" -ForegroundColor Cyan
Write-Host "Backend:   http://localhost:$BackendPort/api" -ForegroundColor Cyan
Write-Host "Summary:   http://localhost:$BackendPort/api/dashboard/summary" -ForegroundColor Cyan
Write-Host ""
Write-Host "Two new windows have been opened:" -ForegroundColor Yellow
Write-Host "  1. Backend API server" -ForegroundColor Gray
Write-Host "  2. Frontend dev server" -ForegroundColor Gray
Write-Host ""
Write-Host "Press Ctrl+C in either window to stop" -ForegroundColor Yellow
Write-Host ""
