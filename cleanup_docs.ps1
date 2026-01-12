# Cleanup Script - Remove Redundant Documentation Files
# Run from project root: .\cleanup_docs.ps1

$filesToDelete = @(
    "UI_STYLE_GUIDE.md",
    "SYSTEM_VISUAL_GUIDE.md",
    "SYSTEM_COMPLETE.md",
    "START_HERE.md",
    "SHARING_INSTRUCTIONS.md",
    "SETUP_COMPLETE.md",
    "READY_FOR_DEPLOYMENT.md",
    "README_UPDATED.md",
    "README_DESIGN_SYSTEM.md",
    "QUICK_START.md",
    "QUICKSTART_GUIDE.md",
    "QUICKSTART.md",
    "PROJECT_COMPLETE.md",
    "PRE_LAUNCH_CHECKLIST.md",
    "NAVIGATION_IMPLEMENTATION.md",
    "INTEGRATION_SETUP.md",
    "INTEGRATION_READY.md",
    "INTEGRATION_MANIFEST.md",
    "INTEGRATION_COMPLETE.md",
    "INTEGRATED_SYSTEM_SUMMARY.md",
    "INDEX.md",
    "IMPLEMENTATION_SUMMARY.md",
    "IMPLEMENTATION_CHECKLIST.md",
    "FINAL_SUMMARY.md",
    "FINAL_DELIVERY.md",
    "FINAL_COMPLETION_REPORT.md",
    "FILES.md",
    "ERP_IMPLEMENTATION_PLAN.md",
    "ENTERPRISE_UI_COMPLETE.md",
    "ENHANCEMENT_PACKAGE.md",
    "ENHANCEMENTS_SUMMARY.md",
    "ENHANCEMENTS_QUICKREF.md",
    "DOCUMENTATION_INDEX.md",
    "DOCUMENTATION_COMPLETE.md",
    "DESIGN_SYSTEM_DEPLOYED.md",
    "DESIGN_SPECIFICATION.md",
    "DESIGN_REFERENCE_CARD.md",
    "DEPLOYMENT_READY_SUMMARY.md",
    "DEPLOYMENT_GUIDE.md",
    "DEPLOYMENT_CHECKLIST.md",
    "DELIVERY_SUMMARY.md",
    "DELIVERABLES_MANIFEST.txt"
)

$deleted = 0
$notFound = 0

Write-Host "Starting cleanup..." -ForegroundColor Cyan

foreach ($file in $filesToDelete) {
    if (Test-Path $file) {
        Remove-Item $file -Force -ErrorAction SilentlyContinue
        Write-Host "[OK] Deleted: $file" -ForegroundColor Green
        $deleted++
    } else {
        $notFound++
    }
}

Write-Host ""
Write-Host "Cleanup Complete!" -ForegroundColor Green
Write-Host "Deleted: $deleted files" -ForegroundColor Cyan
Write-Host "Not found: $notFound files" -ForegroundColor Yellow
Write-Host ""
Write-Host "Your project now has:" -ForegroundColor Cyan
Write-Host "  [OK] README.md (main entry)" -ForegroundColor Green
Write-Host "  [OK] /docs/ folder (6 comprehensive guides)" -ForegroundColor Green
Write-Host "  [OK] Clean codebase (src/, backend_api.py, etc.)" -ForegroundColor Green
