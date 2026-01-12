#!/usr/bin/env python3
"""
KPI Reporting System - Live Demo
Demonstrates complete workflow with dummy data and free-tier AI
"""

import argparse
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any
import pandas as pd

parser = argparse.ArgumentParser(description="KPI Reporting System Demo")
parser.add_argument("--input-csv", help="Optional work orders CSV (columns: order_id, customer, amount, status, days_to_complete, created_date, completed_date)")
parser.add_argument("--year", type=int, default=2026, help="Base year for dummy data generation (default: 2026)")
parser.add_argument("--export-dir", default="reports/powerbi_export", help="Export directory for Power BI files")
parser.add_argument("--skip-validation", action="store_true", help="Skip validation step")
parser.add_argument("--skip-insights", action="store_true", help="Skip insights step")
parser.add_argument("--skip-export", action="store_true", help="Skip writing CSV/JSON outputs")
args = parser.parse_args()

print("\n" + "="*70)
print("KPI REPORTING SYSTEM - LIVE DEMONSTRATION")
print("="*70)
print()

# ============================================================================
# 1. LOAD/GENERATE DUMMY DATA
# ============================================================================
print(f"[1] Preparing Work Order Data ({args.year})...")

def load_or_generate_work_orders() -> pd.DataFrame:
    if args.input_csv and os.path.isfile(args.input_csv):
        df: pd.DataFrame = pd.read_csv(
            args.input_csv,
            parse_dates=['created_date', 'completed_date'],
        )
        print(f"  [OK] Loaded {len(df)} work orders from {args.input_csv}")
        return df

    base_year = args.year
    start_date = datetime(base_year, 1, 1)
    return pd.DataFrame({
        'order_id': ['WO001', 'WO002', 'WO003', 'WO004', 'WO005'],
        'customer': ['Acme Corp', 'Beta Inc', 'Gamma LLC', 'Delta Co', 'Epsilon Ltd'],
        'amount': [50000, 75000, 120000, 45000, 95000],
        'status': ['Completed', 'In Progress', 'Completed', 'Pending', 'Completed'],
        'days_to_complete': [5, None, 3, 0, 7],
        'created_date': pd.date_range(start=start_date, periods=5),
        'completed_date': [
            datetime(base_year, 1, 6),
            None,
            datetime(base_year, 1, 4),
            None,
            datetime(base_year, 1, 8)
        ]
    })

work_orders = load_or_generate_work_orders()

print(f"  [OK] Ready {len(work_orders)} work orders")
print(work_orders[['order_id', 'customer', 'amount', 'status']].to_string())
print()

# ============================================================================
# 2. CALCULATE KPIs (Rule-Based - No AI Cost)
# ============================================================================
print("[2] Calculating KPIs...")

def calculate_kpis(df: pd.DataFrame) -> Dict[str, float]:
    """Calculate key performance indicators"""
    kpis: Dict[str, float] = {}
    
    # Completion Rate
    completed = len(df[df['status'] == 'Completed'])
    kpis['completion_rate'] = (completed / len(df) * 100) if len(df) > 0 else 0
    
    # Average Order Value
    kpis['avg_order_value'] = df['amount'].mean()
    
    # Total Revenue
    kpis['total_revenue'] = df['amount'].sum()
    
    # Average Days to Complete
    completed_orders = df[df['status'] == 'Completed'].dropna(subset=['days_to_complete'])
    kpis['avg_days_to_complete'] = completed_orders['days_to_complete'].mean()
    
    # On-Time Delivery Rate (assume SLA of 5 days)
    sla_days = 5
    on_time = len(completed_orders[completed_orders['days_to_complete'] <= sla_days])
    kpis['on_time_rate'] = (on_time / len(completed_orders) * 100) if len(completed_orders) > 0 else 0
    
    return kpis

kpis = calculate_kpis(work_orders)

print("  Key Performance Indicators:")
print(f"    - Completion Rate:      {kpis['completion_rate']:.1f}%")
print(f"    - Average Order Value:  ${kpis['avg_order_value']:,.2f}")
print(f"    - Total Revenue:        ${kpis['total_revenue']:,.2f}")
print(f"    - Avg Days to Complete: {kpis['avg_days_to_complete']:.1f} days")
print(f"    - On-Time Rate (SLA=5d): {kpis['on_time_rate']:.1f}%")
print()

# ============================================================================
# 3. VALIDATE KPI RESULTS (Rule-Based Validation)
# ============================================================================
validation_results: List[Tuple[str, str]] = []
if not args.skip_validation:
    print("[3] Validating KPI Results...")

    # Completion Rate should be 60%+
    if kpis['completion_rate'] >= 60:
        validation_results.append(("[OK] Completion rate above threshold (60%+)", "PASS"))
    else:
        validation_results.append(("[WARN] Completion rate below target", "WARN"))

    # Revenue should be positive
    if kpis['total_revenue'] > 0:
        validation_results.append(("[OK] Revenue positive", "PASS"))
    else:
        validation_results.append(("[FAIL] No revenue detected", "FAIL"))

    # Average order value reasonable
    if 40000 <= kpis['avg_order_value'] <= 150000:
        validation_results.append(("[OK] Average order value within range", "PASS"))
    else:
        validation_results.append(("[WARN] Unusual average order value", "WARN"))

    # On-time rate should be above 50%
    if kpis['on_time_rate'] >= 50:
        validation_results.append(("[OK] On-time delivery above 50%", "PASS"))
    else:
        validation_results.append(("[WARN] On-time delivery needs improvement", "WARN"))

    for msg, status in validation_results:
        print(f"  {msg}")
    print()

# ============================================================================
# 4. GENERATE AI INSIGHTS (Using Free Tier - Conditional)
# ============================================================================
if not args.skip_insights:
    print("[4] Generating AI Insights...")
    print("  (Using rule-based summary to avoid API calls)")
    print()

# Prepare summary for AI (derived data only - cost optimization)
summary_data: Dict[str, Any] = {
    "period": "Q1 2025",
    "metrics": {
        "total_orders": len(work_orders),
        "completed_orders": len(work_orders[work_orders['status'] == 'Completed']),
        "pending_orders": len(work_orders[work_orders['status'] == 'Pending']),
        "completion_rate_pct": round(kpis['completion_rate'], 1),
        "total_revenue_usd": round(kpis['total_revenue']),
        "avg_order_value_usd": round(kpis['avg_order_value']),
        "avg_days_to_complete": round(kpis['avg_days_to_complete'], 1),
        "on_time_rate_pct": round(kpis['on_time_rate'], 1)
    },
    "validations": [r[0] for r in validation_results if r[1] != "FAIL"]
}

insights: List[str] = []
if not args.skip_insights:
    # Rule-based insight generation (0 AI cost)
    if kpis['completion_rate'] >= 80:
        insights.append("Strong order completion performance with 80%+ completion rate")
    elif kpis['completion_rate'] >= 60:
        insights.append("Solid completion rate at 60-80%. Monitor pending orders.")
    else:
        insights.append("Completion rate below 60%. Investigate bottlenecks.")

    if kpis['on_time_rate'] >= 80:
        insights.append("Excellent on-time delivery - SLA targets being met consistently")
    elif kpis['on_time_rate'] >= 50:
        insights.append("On-time delivery at 50-80%. Room for optimization.")
    else:
        insights.append("On-time delivery below 50%. Urgent process review needed.")

    revenue_trend = "Stable revenue base established with positive momentum"
    insights.append(revenue_trend)

    print("  AI-Generated Insights (Rule-Based Summary):")
    for i, insight in enumerate(insights, 1):
        print(f"    {i}. {insight}")
    print()

# ============================================================================
# 5. POWER BI DATA EXPORT
# ============================================================================
print("[5] Preparing Power BI Export...")

# Create fact table
fact_table: pd.DataFrame = work_orders.copy()
fact_table['revenue_variance'] = fact_table['amount'] - kpis['avg_order_value']
fact_table['sla_compliant'] = fact_table['days_to_complete'] <= 5

# Create summary table
summary_table: pd.DataFrame = pd.DataFrame({
    'metric': [
        'Total Orders',
        'Completed Orders',
        'Pending Orders',
        'Total Revenue',
        'Avg Order Value',
        'Completion Rate %',
        'On-Time Delivery %'
    ],
    'value': [
        len(work_orders),
        len(work_orders[work_orders['status'] == 'Completed']),
        len(work_orders[work_orders['status'] == 'Pending']),
        kpis['total_revenue'],
        kpis['avg_order_value'],
        kpis['completion_rate'],
        kpis['on_time_rate']
    ]
})

print(f"  [OK] Fact Table: {len(fact_table)} records")
print(f"  [OK] Summary Table: {len(summary_table)} metrics")
print()

# ============================================================================
# 6. EXPORT RESULTS
# ============================================================================
if not args.skip_export:
    print("[6] Exporting Reports...")

    export_dir = args.export_dir
    os.makedirs(os.path.dirname(export_dir), exist_ok=True) if os.path.dirname(export_dir) else None
    os.makedirs(export_dir, exist_ok=True)

    fact_csv = os.path.join(export_dir, 'fact_table.csv')
    summary_csv = os.path.join(export_dir, 'summary_metrics.csv')
    json_path = os.path.join(export_dir, 'kpi_report.json')

    fact_table.to_csv(fact_csv, index=False)
    summary_table.to_csv(summary_csv, index=False)

    export_data: Dict[str, Any] = {
        'timestamp': datetime.now().isoformat(),
        'kpis': kpis,
        'insights': insights,
        'validations': [r[0] for r in validation_results] if validation_results else [],
        'data_summary': {
            'total_orders': len(work_orders),
            'report_period': f"Q1 {args.year}"
        }
    }

    with open(json_path, 'w') as f:
        json.dump(export_data, f, indent=2, default=str)

    print(f"  [OK] fact_table.csv exported -> {fact_csv}")
    print(f"  [OK] summary_metrics.csv exported -> {summary_csv}")
    print(f"  [OK] kpi_report.json exported -> {json_path}")
    print()

# ============================================================================
# 7. SUMMARY REPORT
# ============================================================================
print("="*70)
print("REPORT SUMMARY")
print("="*70)
print()
print(f"Data Period: Q1 {args.year}")
print(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print()
print("Key Metrics:")
print(f"  Total Orders Processed:    {len(work_orders)}")
print(f"  Successfully Completed:    {len(work_orders[work_orders['status'] == 'Completed'])}")
print(f"  Total Revenue Generated:   ${kpis['total_revenue']:,.2f}")
print(f"  Average Order Value:       ${kpis['avg_order_value']:,.2f}")
print(f"  Completion Rate:           {kpis['completion_rate']:.1f}%")
print(f"  On-Time Delivery:          {kpis['on_time_rate']:.1f}%")
print()
print("Files Generated:")
if not args.skip_export:
    print(f"  {os.path.join(args.export_dir, 'fact_table.csv')}")
    print(f"  {os.path.join(args.export_dir, 'summary_metrics.csv')}")
    print(f"  {os.path.join(args.export_dir, 'kpi_report.json')}")
print()
print("="*70)
print("SUCCESS: KPI Reporting Pipeline Completed")
print("="*70)
print()
