@echo off
title Share KPI Reports with Friends
color 0A

echo ============================================
echo    SHARE KPI REPORTS WITH FRIENDS
echo ============================================
echo.

powershell -ExecutionPolicy Bypass -File "setup_ngrok_share.ps1"

pause
