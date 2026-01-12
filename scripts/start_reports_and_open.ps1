Param(
    [int]$Port = 8000,
    [switch]$OpenReports
)

function Test-Server {
    param([int]$p)
    try {
        Invoke-WebRequest -Uri "http://localhost:$p" -UseBasicParsing -TimeoutSec 2 | Out-Null
        return $true
    } catch {
        return $false
    }
}

$env:REPORT_SERVER_PORT = $Port

if (-not (Test-Server -p $Port)) {
    Write-Host "Starting reports server on port $Port..."
    Start-Process -FilePath "python" -ArgumentList ".\scripts\serve_reports.py" -WindowStyle Minimized | Out-Null
    for ($i=0; $i -lt 20; $i++) {
        if (Test-Server -p $Port) { break }
        Start-Sleep -Milliseconds 500
    }
}

Start-Process "http://localhost:$Port"
if ($OpenReports) {
    Start-Process "http://localhost:$Port/reports/powerbi_export/KPI_Dashboard_Report.pdf"
    Start-Process "http://localhost:$Port/reports/powerbi_export/fact_table.csv"
    Start-Process "http://localhost:$Port/reports/powerbi_export/kpi_report.json"
}

Write-Host "Browser opened. Use Ctrl+C to stop server in its terminal."
