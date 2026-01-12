Param(
    [int]$BackendPort = 5000,
    [int]$FrontendPort = 5173,
    [switch]$SkipPipeline,
    [switch]$SkipTests,
    [switch]$SkipDev,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $Root

Write-Host ""
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host "  KPI Dashboard - Full Automation Pipeline" -ForegroundColor Cyan
Write-Host "=================================================" -ForegroundColor Cyan
Write-Host ""

# Verify venv
$PythonExe = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    Write-Error "Virtual environment not found. Run: python -m venv .venv"
}

# Stage 1: Run data pipeline
if (-not $SkipPipeline) {
    Write-Host "[Stage 1/3] Running KPI pipeline (fresh data generation)..." -ForegroundColor Yellow
    Write-Host ""
    & $PythonExe optimized_pipeline.py
    Write-Host ""
    Write-Host "[OK] Pipeline complete - reports, exports, and logs generated" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "[SKIP] Pipeline generation (use existing data)" -ForegroundColor Gray
    Write-Host ""
}

# Stage 2: Run tests/validation
if (-not $SkipTests) {
    Write-Host "[Stage 2/3] Running validation & tests..." -ForegroundColor Yellow
    Write-Host ""
    & $PythonExe testing_integration.py
    Write-Host ""
    Write-Host "[OK] Validation complete - test logs generated" -ForegroundColor Green
    Write-Host ""
} else {
    Write-Host "[SKIP] Tests (existing validation logs kept)" -ForegroundColor Gray
    Write-Host ""
}

# Stage 3: Start dev environment
if (-not $SkipDev) {
    Write-Host "[Stage 3/3] Starting development environment..." -ForegroundColor Yellow
    Write-Host ""

    # Install deps
    Write-Host "  [a] Installing Node dependencies..." -ForegroundColor Cyan
    npm install 2>&1 | Out-Null
    Write-Host "  [OK] Node dependencies installed" -ForegroundColor Green

    # Create output directories
    Write-Host "  [b] Creating output directories..." -ForegroundColor Cyan
    @('reports', 'reports/ai_cost_logs', 'reports/test_logs', 'reports/powerbi_export', '.report_cache', '.delta_state') | ForEach-Object {
        New-Item -ItemType Directory -Path $_ -Force | Out-Null
    }
    Write-Host "  [OK] Directories ready" -ForegroundColor Green

    # Start backend
    Write-Host "  [c] Starting backend API (port $BackendPort)..." -ForegroundColor Cyan
    $env:API_PORT = $BackendPort
    $env:FLASK_DEBUG = "false"
    $env:FRONTEND_ORIGINS = "http://localhost:$FrontendPort"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$Root'; `$env:API_PORT=$BackendPort; `$env:FLASK_DEBUG='false'; `$env:FRONTEND_ORIGINS='http://localhost:$FrontendPort'; & '$PythonExe' backend_api.py" -WindowStyle Normal
    Start-Sleep -Seconds 3
    Write-Host "  [OK] Backend started" -ForegroundColor Green

    # Start frontend
    Write-Host "  [d] Starting frontend dev server (port $FrontendPort)..." -ForegroundColor Cyan
    $env:VITE_API_URL = "http://localhost:$BackendPort/api"
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$Root'; `$env:VITE_API_URL='http://localhost:$BackendPort/api'; npm run dev" -WindowStyle Normal
    Start-Sleep -Seconds 4
    Write-Host "  [OK] Frontend started" -ForegroundColor Green

    # Open browser
    if (-not $NoBrowser) {
        Write-Host "  [e] Opening browser..." -ForegroundColor Cyan
        Start-Sleep -Seconds 2
        Start-Process "http://localhost:$FrontendPort"
        Write-Host "  [OK] Browser opened" -ForegroundColor Green
    }

    Write-Host ""
    Write-Host "=================================================" -ForegroundColor Green
    Write-Host "  Development Environment Ready!" -ForegroundColor Green
    Write-Host "=================================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Frontend:  http://localhost:$FrontendPort" -ForegroundColor Cyan
    Write-Host "Backend:   http://localhost:$BackendPort/api" -ForegroundColor Cyan
    Write-Host "Summary:   http://localhost:$BackendPort/api/dashboard/summary" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Generated Outputs:" -ForegroundColor Yellow
    Write-Host "  - reports/powerbi_export/*.csv (fact tables)" -ForegroundColor Gray
    Write-Host "  - reports/*.json (quarterly reports)" -ForegroundColor Gray
    Write-Host "  - reports/test_logs/*.json (validation results)" -ForegroundColor Gray
    Write-Host "  - reports/ai_cost_logs/*.json (cost tracking)" -ForegroundColor Gray
    Write-Host ""
    Write-Host "Two new windows opened:" -ForegroundColor Yellow
    Write-Host "  1. Backend API server (Ctrl+C to stop)" -ForegroundColor Gray
    Write-Host "  2. Frontend dev server (Ctrl+C to stop)" -ForegroundColor Gray
    Write-Host ""
} else {
    Write-Host "[SKIP] Development environment (data ready for manual testing)" -ForegroundColor Gray
    Write-Host ""
}

Write-Host "=================================================" -ForegroundColor Green
Write-Host "  All Done!" -ForegroundColor Green
Write-Host "=================================================" -ForegroundColor Green
Write-Host ""
