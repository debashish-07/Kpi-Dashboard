# KPI Design Patterns

## What is a KPI?

A KPI is a **measurable value** that indicates how effectively an objective is being achieved.

### KPI Anatomy

```json
{
  "id": "otd",
  "name": "On-Time Delivery",
  "owner": "Logistics",
  "target": 95,
  "unit": "%",
  "threshold": {
    "warning": 90,
    "critical": 85
  },
  "severity": "high",
  "calculationRule": "on_time_delivery_rule"
}
```

## KPI Classification

### By Time Horizon
- **Leading**: Predict future performance (e.g., orders in queue)
- **Lagging**: Measure past performance (e.g., delivery rate)

### By Responsibility
- **Activity KPIs**: Count actions (orders, shipments)
- **Performance KPIs**: Measure quality (on-time %, ageing)
- **Strategic KPIs**: Business outcomes (revenue, retention)

## Threshold Design

### Two-Level Thresholds

```
Critical (Red)   ← Performance failing
Warning (Yellow) ← Performance at risk
Target (Green)   ← Performance on track
```

**Example: On-Time Delivery**
- Target: 95% (Green)
- Warning: 90% (Yellow)
- Critical: 85% (Red)

### When to Use Different Severity Levels

| Level    | Response Time | Action | Example |
|---------|--------------|--------|---------|
| Critical | Immediate (1 hr) | Executive escalation | OTD < 80% |
| High    | Same day (4 hrs) | Manager review | OTD < 90% |
| Medium  | 1-2 days | Team discussion | OTD < 95% |
| Low     | Weekly | Monitoring | Minor variance |

## Calculation Patterns

### Pattern 1: Simple Count
```
Metric: Total Orders Processed
Rule: COUNT(orders WHERE status='completed' AND month=current_month)
```

### Pattern 2: Percentage KPI
```
Metric: On-Time Delivery %
Rule: (Orders_OnTime / Total_Orders) * 100
WHERE completed_date <= due_date
```

### Pattern 3: Aging/Duration
```
Metric: Average Processing Days
Rule: AVG(days_to_complete) 
WHERE status='completed' AND month=current_month
```

### Pattern 4: Complex Multi-Step
```
Metric: Order Quality Score
Rule: (% On-Time * 0.4) + (% Error-Free * 0.3) + (Customer Satisfaction * 0.3)
Dependencies: Multiple sub-KPIs
```

## Confidence Score Calculation

Confidence = (Data_Completeness × Weight₁) + (Rule_Success × Weight₂) + (Temporal_Coverage × Weight₃)

### Data Completeness
- 100% = All expected records present
- 95% = 1-2 records missing
- 80% = 5-10% data gaps

### Rule Success
- 100% = Rule executed without errors
- 90% = Minor warnings ignored
- 70% = Used fallback logic

### Temporal Coverage
- 100% = All months in period have data
- 85% = 1 month missing
- 70% = 2+ months missing

## Ownership & Accountability

### Primary Owner
- **Responsibility**: Delivers KPI improvement
- **Review Frequency**: Daily/Weekly
- **Action Authority**: Can adjust targets, escalate issues

### Secondary Owners
- **Responsibility**: Support primary owner
- **Review Frequency**: Weekly/Monthly
- **Action Authority**: Contribute data, analysis

### Escalation Path
```
Team Member → Department Lead → Manager → VP → Director
```

**Auto-Escalate When:**
- Critical threshold breached for 2+ days
- Confidence score drops below 70%
- Data source unavailable

## Anti-Patterns to Avoid

❌ **Too Many KPIs**: Dilutes focus (max 5-7 per dashboard)
❌ **Conflicting Targets**: When optimizing one breaks another
❌ **Lagging-Only KPIs**: No early warning capability
❌ **Unclear Ownership**: Accountability paralysis
❌ **No Baseline**: Can't measure improvement
