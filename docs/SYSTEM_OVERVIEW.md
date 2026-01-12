# System Overview

## What is This System?

An **enterprise KPI governance and reporting platform** that transforms raw operational data into decision-ready insights. It's not just a dashboard—it's a governed system that defines, validates, monitors, and explains KPIs.

## Core Capabilities

### 1. Real-Time KPI Monitoring
- **On-Time Delivery (OTD):** % of orders delivered on schedule (Target: ≥95%)
- **Work Order Ageing:** Average days from creation to delivery (Target: ≤2 days)
- **Revenue Tracking:** Monthly and quarterly revenue by sales channel
- **Order Volume:** Daily, monthly, quarterly order counts
- **Delivery Performance:** On-time vs. late delivery tracking

### 2. Advanced Reporting
- **Quarterly Reports:** Executive summaries with PDF export
- **Monthly Breakdowns:** Granular analysis by period
- **Trend Analysis:** Period-over-period comparison with moving averages
- **Power BI Export:** Ready-to-use dataset for external BI tools

### 3. Operational Intelligence
- **Decision Readiness Indicators:** Real-time confidence scores for decisions
- **Exception Alerts:** Automatic detection of KPI breaches
- **Context-Aware Assistant:** AI-powered Q&A with rule-first logic
- **Team Collaboration:** Chat-based coordination with message history

### 4. Cost-Optimized AI
- **Rule-First Approach:** 99% of queries answered by business rules
- **AI Fallback:** Only invokes AI for complex analysis
- **Budget Control:** Daily/monthly limits with alerts
- **Result Caching:** Reuses insights for similar patterns

## User Roles

| Role | Access | Primary Use |
|------|--------|------------|
| **Admin** | Full system access, config editing, team management | System governance, strategic planning |
| **Manager** | Dashboard, reports, alerts, team chat | Operational oversight, decision-making |
| **Analyst** | Dashboard, reports, export | Data analysis, trend identification |
| **Viewer** | Dashboard, reports (read-only) | Stakeholder visibility |

## Data Sources

- **Work Orders CSV:** `data/work_orders.csv` (creation, status, assigned owner)
- **Deliveries CSV:** `data/deliveries.csv` (scheduled vs. actual delivery dates)
- **Dynamic Data:** Real-time calculations from API endpoints

## Key Metrics & Targets

| KPI | Calculation | Target | Severity |
|-----|------------|--------|----------|
| OTD % | On-time / Total deliveries × 100 | ≥95% | Critical if <90% |
| WO Ageing | Avg days from creation to delivery | ≤2 days | Warning if >3 days |
| Monthly Revenue | Sum of order values | Depends on plan | Critical if <80% plan |
| Order Count | Total orders processed | Depends on plan | Warning if <90% plan |

## System Components

### Frontend
- React 19 with Vite for fast development
- Tailwind CSS for consistent styling
- Real-time state management via Context API
- Responsive design for mobile/tablet

### Backend
- Flask REST API with 18 endpoints
- Pandas for data processing
- Gemini AI for complex analysis
- Smart caching for performance

### Data
- CSV-based data pipeline
- Delta processing for incremental updates
- Validation framework for data quality
- Power BI export for external tools

## Value Proposition

✅ **Governed:** Rule-based, transparent, auditable KPI calculations  
✅ **Accessible:** Dashboard-first design for non-technical users  
✅ **Intelligent:** AI enhancement without AI dependency  
✅ **Cost-Efficient:** 95% reduction in AI spend vs. naive approach  
✅ **Scalable:** Modular architecture for adding new KPIs and roles  

---

Next: Read [ARCHITECTURE.md](ARCHITECTURE.md) for technical details.
