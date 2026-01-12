# KPI System - PowerShell Startup Script (Windows)
# Usage: .\start-powershell.ps1

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "KPI WORK ORDER SYSTEM - STARTUP" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Set error action
$ErrorActionPreference = "Stop"

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "[OK] Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python and add it to PATH" -ForegroundColor Red
    exit 1
}

# Check Node.js
Write-Host "Checking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version 2>&1
    Write-Host "[OK] Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Node.js is not installed or not in PATH" -ForegroundColor Red
    Write-Host "Please install Node.js from https://nodejs.org" -ForegroundColor Red
    exit 1
}

Write-Host ""

# Virtual Environment Setup
$VENV_DIR = ".venv"
$VENV_PY = "$VENV_DIR\Scripts\python.exe"
$VENV_PIP = "$VENV_DIR\Scripts\pip.exe"

# Create venv if not exists
if (-not (Test-Path $VENV_DIR)) {
    Write-Host "Creating virtual environment..." -ForegroundColor Yellow
    & python -m venv $VENV_DIR
    Write-Host "[OK] Virtual environment created" -ForegroundColor Green
} else {
    Write-Host "[OK] Virtual environment already exists" -ForegroundColor Green
}

Write-Host ""

# Upgrade pip
Write-Host "Upgrading pip..." -ForegroundColor Yellow
& $VENV_PY -m pip install --upgrade pip 2>&1 | Out-Null
Write-Host "[OK] pip upgraded" -ForegroundColor Green

# Install Python dependencies
Write-Host "Installing Python dependencies..." -ForegroundColor Yellow
$pipOutput = & $VENV_PY -m pip install -r requirements.txt 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Failed to install Python dependencies:" -ForegroundColor Red
    Write-Host $pipOutput -ForegroundColor Red
    exit 1
}
Write-Host "[OK] Python dependencies installed" -ForegroundColor Green

Write-Host ""

# Install Node dependencies if needed
if (-not (Test-Path "node_modules")) {
    Write-Host "Installing Node dependencies..." -ForegroundColor Yellow
    $npmOutput = npm install 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[ERROR] Failed to install Node dependencies:" -ForegroundColor Red
        Write-Host $npmOutput -ForegroundColor Red
        exit 1
    }
    Write-Host "[OK] Node dependencies installed" -ForegroundColor Green
} else {
    Write-Host "[OK] Node dependencies already installed" -ForegroundColor Green
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "STARTING SERVICES" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

# Start backend in new PowerShell window
Write-Host "Starting Backend API Server (port 5000)..." -ForegroundColor Yellow
$backendScript = @"
cd "$PWD"
Write-Host "Backend starting..." -ForegroundColor Green
& "$VENV_PY" backend_api.py
"@
Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript -WindowStyle Normal

# Wait for backend to start
Write-Host "Waiting 3 seconds for backend to initialize..." -ForegroundColor Gray
Start-Sleep -Seconds 3

# Start frontend in new PowerShell window
Write-Host "Starting Frontend Development Server (port 5173)..." -ForegroundColor Yellow
$frontendScript = @"
cd "$PWD"
Write-Host "Frontend starting..." -ForegroundColor Green
npm run dev
"@
Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript -WindowStyle Normal

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "[OK] Both services started!" -ForegroundColor Green
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Frontend:  http://localhost:5173" -ForegroundColor Cyan
Write-Host "Backend:   http://localhost:5000/api/health" -ForegroundColor Cyan
Write-Host ""
Write-Host "Check the separate windows for service output." -ForegroundColor Yellow
Write-Host "Press Ctrl+C in the service windows to stop them." -ForegroundColor Yellow
Write-Host ""
Write-Host "Tip: If ports are already in use, set custom port:" -ForegroundColor Gray
Write-Host "  `$env:API_PORT = 5001" -ForegroundColor Gray
Write-Host ""
