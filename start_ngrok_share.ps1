#!/usr/bin/env powershell
<#
.SYNOPSIS
    Automated Ngrok Sharing for KPI Dashboard
    
.DESCRIPTION
    Starts web server and ngrok tunnel automatically
    Extracts and displays the public share URL
    
.EXAMPLE
    .\start_ngrok_share.ps1
#>

Set-Location "C:\Users\DEBASHISH ROUT L\OneDrive\Desktop\KPI work order"

Write-Host "`n" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host "  KPI DASHBOARD - AUTOMATED NGROK SHARING" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""

# Check ngrok installation
$ngrokPath = "$env:USERPROFILE\Desktop\ngrok.exe"
if (-not (Test-Path $ngrokPath)) {
    Write-Host "ERROR: ngrok.exe not found on Desktop!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Setup Instructions:" -ForegroundColor Yellow
    Write-Host "  1. Download: https://ngrok.com/download" -ForegroundColor Cyan
    Write-Host "  2. Extract ngrok.exe to Desktop" -ForegroundColor Cyan
    Write-Host "  3. Sign up at: https://dashboard.ngrok.com/signup" -ForegroundColor Cyan
    Write-Host "  4. Copy authtoken from dashboard" -ForegroundColor Cyan
    Write-Host "  5. Run: cd `$env:USERPROFILE\Desktop" -ForegroundColor Cyan
    Write-Host "  6. Run: .\ngrok.exe config add-authtoken YOUR_TOKEN" -ForegroundColor Cyan
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

# Start Python web server
Write-Host "[1/2] Starting KPI web server on port 8000..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", ".\.venv\Scripts\python share_reports.py" -WindowStyle Normal

Start-Sleep -Seconds 3

# Start ngrok tunnel
Write-Host "[2/2] Starting ngrok tunnel..." -ForegroundColor Cyan
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd `$env:USERPROFILE\Desktop; .\ngrok.exe http 8000" -WindowStyle Normal

Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host "  SETUP COMPLETE!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Two new windows opened:" -ForegroundColor Yellow
Write-Host "  1. KPI Web Server (port 8000)" -ForegroundColor Cyan
Write-Host "  2. Ngrok Tunnel (shows public URL)" -ForegroundColor Cyan
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host "  1. Look at the Ngrok window" -ForegroundColor Cyan
Write-Host "  2. Find the line: Forwarding https://xxxxxx.ngrok-free.app" -ForegroundColor Cyan
Write-Host "  3. Copy that URL" -ForegroundColor Cyan
Write-Host "  4. Send to friends via WhatsApp/Email/Text" -ForegroundColor Cyan
Write-Host ""
Write-Host "Your friends can:" -ForegroundColor Green
Write-Host "  - Click the link from anywhere in world" -ForegroundColor Green
Write-Host "  - View KPI dashboard in browser" -ForegroundColor Green
Write-Host "  - Download PDF/PNG reports" -ForegroundColor Green
Write-Host "  - Download CSV/JSON data" -ForegroundColor Green
Write-Host ""
Write-Host "============================================================" -ForegroundColor Green
Write-Host ""

Read-Host "Press Enter to exit this window (servers keep running)"
