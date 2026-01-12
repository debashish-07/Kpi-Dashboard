#!/usr/bin/env python3
"""Check report files exist and print absolute paths."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = [
    "reports/powerbi_export/KPI_Dashboard_Report.pdf",
    "reports/powerbi_export/fact_table.csv",
    "reports/powerbi_export/kpi_report.json",
]

def main():
    print(f"Repository root: {ROOT}")
    for f in FILES:
        p = ROOT / f
        exists = p.exists()
        print(f"{f}: {'FOUND' if exists else 'MISSING'} -> {p}")

if __name__ == '__main__':
    main()
