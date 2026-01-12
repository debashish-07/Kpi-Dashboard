Param(
    [int]$Port = 8000,
    [switch]$SkipTests,
    [switch]$NoShare
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$PythonExe = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $PythonExe)) {
    Write-Error "Python venv not found. Create with: python -m venv .venv"
}

function Run-Step {
    param([string]$Label, [ScriptBlock]$Action)
    Write-Host "[+] $Label" -ForegroundColor Cyan
    & $Action
}

Run-Step "Run optimized_pipeline.py" { & $PythonExe optimized_pipeline.py }

if (-not $SkipTests) {
    Run-Step "Run testing_integration.py" { & $PythonExe testing_integration.py }
} else {
    Write-Host "[skip] Tests" -ForegroundColor Yellow
}

if (-not $NoShare) {
    Write-Host "[+] Start share_reports.py on port $Port" -ForegroundColor Cyan
    $env:PORT = $Port
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$Root'; $env:PORT=$Port; & '$PythonExe' share_reports.py"
    Start-Process "http://localhost:$Port"
} else {
    Write-Host "[skip] Sharing server" -ForegroundColor Yellow
}

Write-Host "Done." -ForegroundColor Green
