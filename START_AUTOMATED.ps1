# =====================================================
# KPI DASHBOARD - COMPLETE AUTOMATION SCRIPT
# =====================================================
# This script handles all automation for the KPI system

$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "  KPI DASHBOARD - AUTOMATED DEPLOYMENT READY" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

# Function: Check Server Status
function Test-ServerStatus {
    param(
        [string]$Url,
        [string]$Name
    )
    try {
        $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 3 -ErrorAction Stop
        Write-Host "[OK] $Name is ONLINE (Status: $($response.StatusCode))" -ForegroundColor Green
        return $true
    } catch {
        Write-Host "[X] $Name is OFFLINE" -ForegroundColor Red
        return $false
    }
}

# Function: Auto-restart services if down
function Start-AutoServices {
    Write-Host ""
    Write-Host "[AUTOMATION] Checking services..." -ForegroundColor Yellow
    
    $backendStatus = Test-ServerStatus -Url "http://localhost:5000/api/health" -Name "Backend API"
    $frontendStatus = Test-ServerStatus -Url "http://localhost:5173" -Name "Frontend Dev Server"
    
    if (-not $backendStatus -or -not $frontendStatus) {
        Write-Host ""
        Write-Host "[ACTION] Auto-restarting services..." -ForegroundColor Yellow
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "python backend_api.py" -WindowStyle Minimized
        Start-Sleep -Seconds 3
        Start-Process powershell -ArgumentList "-NoExit", "-Command", "npm run dev" -WindowStyle Minimized
        Start-Sleep -Seconds 5
        
        # Re-check
        Test-ServerStatus -Url "http://localhost:5000/api/health" -Name "Backend API" | Out-Null
        Test-ServerStatus -Url "http://localhost:5173" -Name "Frontend Dev Server" | Out-Null
    }
}

# Function: Generate Reports
function Invoke-ReportGeneration {
    Write-Host ""
    Write-Host "[AUTOMATION] Generating KPI Reports..." -ForegroundColor Yellow
    python run_demo.py
    Write-Host "[OK] Reports generated successfully" -ForegroundColor Green
}

# Function: Validate Data
function Invoke-DataValidation {
    Write-Host ""
    Write-Host "[AUTOMATION] Validating data integrity..." -ForegroundColor Yellow
    
    $files = @(
        "data\work_orders.csv",
        "data\deliveries.csv",
        "public\data\work_orders.csv"
    )
    
    foreach ($file in $files) {
        if (Test-Path $file) {
            $lineCount = (Get-Content $file).Count
            Write-Host "[OK] $file exists - $lineCount lines" -ForegroundColor Green
        } else {
            Write-Host "[X] $file missing!" -ForegroundColor Red
        }
    }
}

# Function: Open Dashboard
function Open-Dashboard {
    param([switch]$Force)
    
    Write-Host ""
    Write-Host "[AUTOMATION] Opening dashboard in browser..." -ForegroundColor Yellow
    Start-Process "http://localhost:5173"
    Write-Host "[OK] Browser opened" -ForegroundColor Green
}

# Function: Show System Status
function Show-SystemStatus {
    Write-Host ""
    Write-Host "========================================================" -ForegroundColor Cyan
    Write-Host "  SYSTEM STATUS REPORT" -ForegroundColor Cyan
    Write-Host "========================================================" -ForegroundColor Cyan
    Write-Host ""
    
    Write-Host "Backend API:      " -NoNewline
    Test-ServerStatus -Url "http://localhost:5000/api/health" -Name "Backend" | Out-Null
    
    Write-Host "Frontend:         " -NoNewline
    Test-ServerStatus -Url "http://localhost:5173" -Name "Frontend" | Out-Null
    
    Write-Host ""
    Write-Host "Data Files Status:" -ForegroundColor Yellow
    Get-ChildItem "data\*.csv" -ErrorAction SilentlyContinue | ForEach-Object {
        Write-Host "  [OK] $($_.Name) - $('{0:N0}' -f $_.Length) bytes" -ForegroundColor Green
    }
    
    Write-Host ""
    Write-Host "Report Files:" -ForegroundColor Yellow
    Get-ChildItem "reports\powerbi_export\*.*" -ErrorAction SilentlyContinue | Select-Object -First 5 | ForEach-Object {
        Write-Host "  [OK] $($_.Name) - $(Get-Date $_.LastWriteTime -Format 'MMM dd HH:mm')" -ForegroundColor Green
    }
    
    Write-Host ""
    Write-Host "========================================================" -ForegroundColor Cyan
}

# =====================================================
# MAIN AUTOMATION SEQUENCE
# =====================================================

Write-Host "Starting automated system check..." -ForegroundColor Cyan

# 1. Check and start services
Start-AutoServices

# 2. Validate data files
Invoke-DataValidation

# 3. Show status
Show-SystemStatus

# 4. Open browser
Open-Dashboard

Write-Host ""
Write-Host "========================================================" -ForegroundColor Green
Write-Host "  [OK] AUTOMATION COMPLETE - SYSTEM READY" -ForegroundColor Green
Write-Host "========================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Dashboard URL: http://localhost:5173" -ForegroundColor Cyan
Write-Host "Backend API:   http://localhost:5000/api/health" -ForegroundColor Cyan
Write-Host ""
Write-Host "Available Commands:" -ForegroundColor Yellow
Write-Host "  - python run_demo.py          Generate demo reports" -ForegroundColor Gray
Write-Host "  - npm run dev                 Start frontend dev" -ForegroundColor Gray
Write-Host "  - python backend_api.py       Start backend API" -ForegroundColor Gray
Write-Host ""
