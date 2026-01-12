$files = @(
  "index_backup.html",
  "preview.html",
  "viewer.html",
  "start.bat",
  "start.sh",
  "start_ngrok_share.bat",
  "start_ngrok_share.ps1",
  "setup_ngrok_share.ps1",
  "SHARE_WITH_FRIENDS.bat",
  "SHARING_GUIDE.py",
  "SHARING_INSTRUCTIONS.md",
  "start-powershell.ps1",
  "seed_data.py",
  "backend_simple.py",
  "KPI Work order.zip"
)
$cwd = Split-Path -Parent $MyInvocation.MyCommand.Definition
if (-not $cwd) { $cwd = Get-Location }
$report = Join-Path $cwd "deletion_report.txt"
"Deletion run: $(Get-Date -Format o)" | Out-File $report
foreach ($f in $files) {
    $path = Join-Path $cwd $f
    if (Test-Path -LiteralPath $path) {
        try {
            Remove-Item -LiteralPath $path -Force -Recurse -ErrorAction Stop
            "$f : Deleted" | Out-File $report -Append
            Write-Host "$f : Deleted"
        } catch {
            "$f : Failed - $_" | Out-File $report -Append
            Write-Host "$f : Failed - $_"
        }
    } else {
        "$f : NotFound" | Out-File $report -Append
        Write-Host "$f : NotFound"
    }
}
Write-Host "Cleanup finished. Report written to: $report"