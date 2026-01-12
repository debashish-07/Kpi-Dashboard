# Automated Ngrok Setup and Server Launch
# This script downloads ngrok, sets it up, and starts the sharing server

Write-Host "=== AUTOMATED NGROK SETUP ===" -ForegroundColor Green
Write-Host ""

$ngrokPath = "$env:USERPROFILE\Desktop\ngrok.exe"
$downloadUrl = "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip"
$zipPath = "$env:TEMP\ngrok.zip"

# Step 1: Check if ngrok exists
if (Test-Path $ngrokPath) {
    Write-Host "[OK] Ngrok found on Desktop!" -ForegroundColor Green
} else {
    Write-Host "[1/3] Downloading ngrok..." -ForegroundColor Cyan
    try {
        Invoke-WebRequest -Uri $downloadUrl -OutFile $zipPath -UseBasicParsing
        Write-Host "[OK] Downloaded!" -ForegroundColor Green
        
        Write-Host "[2/3] Extracting..." -ForegroundColor Cyan
        Expand-Archive -Path $zipPath -DestinationPath "$env:USERPROFILE\Desktop" -Force
        Remove-Item $zipPath
        Write-Host "[OK] Extracted to Desktop!" -ForegroundColor Green
    } catch {
        Write-Host "[ERROR] Download failed. Please download manually from: https://ngrok.com/download" -ForegroundColor Red
        exit 1
    }
}

# Step 2: Check if configured
Write-Host ""
Write-Host "[3/3] Configuration Check" -ForegroundColor Cyan

$configPath = "$env:USERPROFILE\.ngrok2\ngrok.yml"
if (Test-Path $configPath) {
    Write-Host "[OK] Ngrok already configured!" -ForegroundColor Green
} else {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host "SETUP REQUIRED (One-time only)" -ForegroundColor Yellow
    Write-Host "========================================" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "1. Go to: https://dashboard.ngrok.com/signup"
    Write-Host "2. Sign up for FREE account"
    Write-Host "3. Copy your authtoken"
    Write-Host "4. Paste it below"
    Write-Host ""
    
    Start-Process "https://dashboard.ngrok.com/signup"
    
    $token = Read-Host "Paste your ngrok authtoken here"
    
    if ($token) {
        & $ngrokPath config add-authtoken $token
        Write-Host "[OK] Configured!" -ForegroundColor Green
    } else {
        Write-Host "[ERROR] No token provided" -ForegroundColor Red
        exit 1
    }
}

# Step 3: Start servers
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "STARTING SERVERS..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Start Python server in background
Write-Host "[1] Starting KPI Report Server..." -ForegroundColor Cyan
$pythonJob = Start-Job -ScriptBlock {
    Set-Location "C:\Users\DEBASHISH ROUT L\OneDrive\Desktop\KPI work order"
    & .\.venv\Scripts\python.exe share_reports.py
}
Start-Sleep -Seconds 3
Write-Host "[OK] Server running on port 8000" -ForegroundColor Green

# Start ngrok
Write-Host "[2] Starting Ngrok Tunnel..." -ForegroundColor Cyan
Write-Host ""
Write-Host "========================================" -ForegroundColor Yellow
Write-Host "COPY THE URL BELOW AND SHARE WITH FRIENDS" -ForegroundColor Yellow
Write-Host "========================================" -ForegroundColor Yellow
Write-Host ""

& $ngrokPath http 8000

# Cleanup when ngrok stops
Write-Host ""
Write-Host "Stopping servers..." -ForegroundColor Yellow
Stop-Job $pythonJob
Remove-Job $pythonJob
Write-Host "Done!" -ForegroundColor Green
