#!/usr/bin/env python3
"""
KPI Report Sharing Guide & Server Setup
Multiple methods to share the PDF report with stakeholders
"""

import os
import json
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading

print("\n" + "="*70)
print("KPI REPORT SHARING GUIDE")
print("="*70)
print()

# Get current directory info
current_dir = os.getcwd()
pdf_path = os.path.join(current_dir, "reports/powerbi_export/KPI_Dashboard_Report.pdf")
base_url = "http://localhost:8000"

print("[1] FILE PATHS FOR SHARING")
print("="*70)
print()

print("Windows File Path (Direct):")
print(f"  {pdf_path}")
print()

print("UNC Network Path (for shared drives):")
unc_path = f"\\\\DEBASHISH-PC\\KPI_Reports\\KPI_Dashboard_Report.pdf"
print(f"  {unc_path}")
print()

print("OneDrive Cloud Path:")
onedrive_path = current_dir.replace("\\", "/")
print(f"  File location: C:/Users/DEBASHISH ROUT L/OneDrive/Desktop/KPI work order/reports/powerbi_export/")
print()

print("[2] SHARING METHODS")
print("="*70)
print()

methods = {
    "1. EMAIL ATTACHMENT": {
        "Steps": [
            "1. Attach KPI_Dashboard_Report.pdf to email",
            "2. Send to: stakeholder@company.com",
            "3. Recipients can download and view in PDF reader",
        ],
        "Pros": "Simple, no setup needed",
        "Cons": "File size 4.7MB, may hit email limits"
    },
    
    "2. SHARED FOLDER (OneDrive/Google Drive)": {
        "Steps": [
            "1. Open C:\\Users\\DEBASHISH ROUT L\\OneDrive",
            "2. Right-click 'Desktop/KPI work order' folder",
            "3. Select 'Share' and add email addresses",
            "4. Paste share link in Teams/Slack",
            "5. Recipients access via web browser",
        ],
        "Pros": "Always up-to-date, cloud backup, easy permissions",
        "Cons": "Requires OneDrive/Google account"
    },
    
    "3. SHAREPOINT (Corporate)": {
        "Steps": [
            "1. Upload to company SharePoint site",
            "2. Set permissions for team/department",
            "3. Share link: https://company.sharepoint.com/.../KPI_Dashboard_Report.pdf",
            "4. Recipients can view/download with SharePoint access",
        ],
        "Pros": "Enterprise-grade, audit trail, version control",
        "Cons": "Requires corporate IT setup"
    },
    
    "4. LOCAL WEB SERVER (This Computer)": {
        "Steps": [
            "1. Run: python share_reports.py",
            "2. Server starts on http://localhost:8000",
            "3. Open in browser to test",
            "4. For network access: http://YOUR-IP:8000",
        ],
        "Pros": "No external tools needed, view in browser",
        "Cons": "Only works while server running"
    },
    
    "5. NETWORK SHARE (Windows)": {
        "Steps": [
            "1. Right-click 'reports' folder > Properties",
            "2. Go to 'Sharing' tab",
            "3. Click 'Share' button",
            "4. Add team members",
            "5. Share path: \\\\DEBASHISH-PC\\reports",
        ],
        "Pros": "Direct network access, works across LAN",
        "Cons": "Both computers must be on same network"
    },
    
    "6. CLOUD UPLOAD (Dropbox/Google Drive)": {
        "Steps": [
            "1. Upload to: https://www.dropbox.com (or Google Drive)",
            "2. Right-click file > 'Share' > Get link",
            "3. Send public/restricted link to team",
            "4. Recipients can view in browser",
        ],
        "Pros": "Public link, no account needed, persistent",
        "Cons": "Data privacy concerns, external service"
    },
}

for method, details in methods.items():
    print(f"\n{method}")
    print("-" * 70)
    for step in details['Steps']:
        print(f"  {step}")
    print(f"\n  Pros:  {details['Pros']}")
    print(f"  Cons:  {details['Cons']}")

print()
print()
print("[3] QUICK SHARE LINKS")
print("="*70)
print()

share_info = {
    "Direct File Path": pdf_path,
    "Reports Folder": os.path.dirname(pdf_path),
    "All Exports": os.path.join(current_dir, "reports/powerbi_export/"),
    "Web Server URL": f"{base_url}/reports/powerbi_export/",
}

for name, path in share_info.items():
    print(f"{name}:")
    print(f"  {path}")
    print()

print()
print("[4] WINDOWS FILE SHARING SETUP")
print("="*70)
print()

print("Step 1: Share the Reports Folder")
print("  1. Right-click: reports/powerbi_export/")
print("  2. Properties > Sharing tab")
print("  3. Click 'Share'")
print("  4. Add team members (or select 'Everyone')")
print("  5. Set permissions: Read or Read/Write")
print("  6. Click 'Share'")
print()

print("Step 2: Get Network Path")
print("  Share path: \\\\DEBASHISH-PC\\powerbi_export")
print("  Other users access via: File Explorer > Network")
print()

print("Step 3: Distribute Access")
print("  Send this to team:")
print("  'Reports are shared at: \\\\DEBASHISH-PC\\powerbi_export'")
print("  'You can access them from: File > Map Network Drive'")
print()

print()
print("[5] CLOUD SHARING (OneDrive)")
print("="*70)
print()

print("If files are in OneDrive:")
print("  1. Right-click KPI_Dashboard_Report.pdf")
print("  2. Click 'Share'")
print("  3. OneDrive opens in browser")
print("  4. Click 'Share' button")
print("  5. Add email addresses or get link")
print("  6. Choose permissions: Edit / View")
print("  7. Send link to team")
print()

onedrive_share_link = "https://1drv.ms/b/s!EXAMPLE-SHARE-LINK"
print(f"Example share link format:")
print(f"  {onedrive_share_link}")
print()

print()
print("[6] EMAIL DISTRIBUTION LIST")
print("="*70)
print()

email_template = """
Subject: KPI Dashboard Report - Q1 2024

Hi Team,

Please find attached the latest KPI Dashboard Report for Q1 2024.

Report Contents:
- Full dashboard with 7 visualization charts
- AI-generated insights and analysis
- Data validations (all passed)
- Complete statistical summary

File: KPI_Dashboard_Report.pdf
Size: 4.7 MB
Date: 2026-01-06

Key Metrics:
- Completion Rate: 60%
- Total Revenue: $385,000
- On-Time Delivery: 66.7%
- Average Order Value: $77,000

To view:
1. Download the attachment
2. Open with Adobe Reader or similar PDF viewer
3. Use full-screen mode for best viewing

For questions, please reply to this email.

Best regards,
Reporting Team
"""

print(email_template)

print()
print("[7] SLACK/TEAMS SHARING")
print("="*70)
print()

slack_message = """
Slack Channel Message:
---
📊 KPI Dashboard Report - Q1 2024
Reports Location: C:\\Users\\DEBASHISH ROUT L\\OneDrive\\Desktop\\KPI work order\\reports\\powerbi_export\\

Quick Access:
• PDF Report: KPI_Dashboard_Report.pdf
• PNG Chart: dashboard_chart.png
• CSV Data: fact_table.csv, summary_metrics.csv
• JSON Export: kpi_report.json

Key Metrics:
✓ Completion Rate: 60%
✓ Revenue: $385,000
✓ On-Time: 66.7%

To access: Ask for shared folder link or download from Reports channel
---
"""

print(slack_message)

print()
print("[8] SCHEDULED AUTO-DISTRIBUTION")
print("="*70)
print()

print("Create a scheduled task to auto-email reports:")
print()
print("PowerShell Script (weekly_email.ps1):")
print("""
# Email credentials
$EmailFrom = "your-email@company.com"
$EmailTo = "team@company.com"
$SMTPServer = "smtp.office365.com"

# Attach report
$AttachmentPath = "C:\\Users\\DEBASHISH ROUT L\\OneDrive\\Desktop\\KPI work order\\reports\\powerbi_export\\KPI_Dashboard_Report.pdf"

# Send email
$SMTPClient = New-Object Net.Mail.SmtpClient($SMTPServer, 587)
$SMTPClient.EnableSsl = $true
$SMTPClient.Credentials = New-Object System.Net.NetworkCredential("user", "password")

$MailMessage = New-Object System.Net.Mail.MailMessage($EmailFrom, $EmailTo)
$MailMessage.Subject = "Weekly KPI Report - $(Get-Date -Format 'yyyy-MM-dd')"
$MailMessage.Body = "See attached KPI Dashboard Report"
$MailMessage.Attachments.Add($AttachmentPath)

$SMTPClient.Send($MailMessage)
$MailMessage.Dispose()

Write-Host "Report sent to $EmailTo"
""")

print()
print("Schedule in Windows Task Scheduler:")
print("  1. Open Task Scheduler")
print("  2. Create Basic Task")
print("  3. Name: 'Weekly KPI Report Distribution'")
print("  4. Trigger: Weekly (e.g., Monday 9 AM)")
print("  5. Action: Run PowerShell script")
print("  6. Script: weekly_email.ps1")
print()

print()
print("[9] RECOMMENDED SHARING METHOD (BEST PRACTICES)")
print("="*70)
print()

print("FOR MOST USERS:")
print("  1. Use OneDrive Sharing (if available)")
print("  2. Alternative: Email PDF attachment")
print("  3. Backup: Network folder share")
print()

print("FOR LARGE TEAMS:")
print("  1. SharePoint (if corporate)")
print("  2. OneDrive team folder")
print("  3. Scheduled email distribution")
print()

print("FOR REAL-TIME DASHBOARDS:")
print("  1. Web server (host on IIS or Apache)")
print("  2. Power BI Service (requires subscription)")
print("  3. Local web dashboard")
print()

print()
print("="*70)
print("CURRENT REPORT STATUS")
print("="*70)
print()

print(f"Report File: {os.path.basename(pdf_path)}")
print(f"Size: {os.path.getsize(pdf_path) / 1024 / 1024:.1f} MB")
print(f"Location: {os.path.dirname(pdf_path)}")
print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()

print("To start sharing:")
print("  1. Choose a method above")
print("  2. Follow the steps")
print("  3. Send link/path to team")
print("  4. Verify recipients can access")
print()

print("="*70)
print()
