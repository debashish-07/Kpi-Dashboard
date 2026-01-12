# AI Cost Optimization & Data Control Strategy

## Overview

This document outlines the AI cost optimization, data security, and intelligent processing strategy implemented in the KPI reporting system.

## Key Principles

### 1. **Derived-Data-Only AI Usage**
- **Policy**: AI receives only aggregated KPIs and summaries, never raw ERP records
- **Implementation**: `SensitiveDataFilter.create_ai_summary()` creates safe AI-consumable summaries
- **Benefit**: Reduces data exposure and significantly lowers token consumption

```python
from ai_cost_optimizer import SensitiveDataFilter

filter = SensitiveDataFilter()
safe_summary = filter.create_ai_summary(
    kpis={'work_order_ageing': 2.5, 'on_time_delivery': 96.5},
    metadata={'period': '2026-01'}
)
# AI only sees aggregated numbers, not source records
```

### 2. **Delta-Based Processing**
- **Policy**: Only newly added or changed ERP data is processed
- **Implementation**: `DeltaProcessor` tracks dataset hashes and identifies changes
- **Benefit**: Avoids repeated training on historical data, reduces cost

```python
from delta_processor import DeltaProcessor

delta = DeltaProcessor()
changed, details = delta.has_dataset_changed('work_orders', df)
if changed:
    delta_records = delta.get_delta_records('work_orders', df, 'work_order_number')
    # Process only new/changed records
```

### 3. **Smart Report Reuse**
- **Policy**: Before generating a report, check if one for the same period already exists
- **Implementation**: `ReportCache` stores and reuses reports with same data hash
- **Benefit**: Eliminates redundant report generation

```python
from delta_processor import SmartReportGenerator

generator = SmartReportGenerator(kpi_config)
needs_regen, analysis = generator.should_regenerate_report(
    period='2026-01', 
    frequency='monthly',
    work_orders_df=wo_df,
    deliveries_df=del_df
)

if not needs_regen:
    print(f"Reusing cached report: {analysis['action']}")
```

### 4. **Rule-First, AI-Second Approach**
- **Policy**: Simple rule-based logic handles normal cases; AI only for exceptions
- **Implementation**: `AIThresholdTrigger.should_invoke_ai()` checks thresholds
- **Benefit**: Keeps most reports simple and rule-based, saves AI budget

```python
from ai_cost_optimizer import AIThresholdTrigger

trigger = AIThresholdTrigger(kpi_config)
should_call_ai, reason = trigger.should_invoke_ai(
    kpi_id='work_order_ageing',
    value=5.2,
    target={'operator': '<=', 'value': 3}
)

# AI only called if deviation > configured threshold
if should_call_ai:
    # Call AI for insight
    pass
else:
    # Use rule-based summary instead
    pass
```

### 5. **Threshold-Based AI Triggering**
- **Policy**: AI is invoked only when KPI deviation exceeds configurable limits
- **Configuration**: Set in `kpi_config.json` under `validation.deviationThreshold`
- **Benefit**: Differentiates between "need" and "want" for AI usage

```json
{
  "validation": {
    "deviationThreshold": 10,
    "minAIConfidence": 0.7
  }
}
```

### 6. **Model Tiering Strategy**
- **Policy**: Lightweight models for routine summaries, advanced models for complex cases
- **Implementation**: `AIThresholdTrigger.select_model_tier()` chooses based on complexity
- **Tiers**:
  - **LIGHTWEIGHT**: Ollama, Claude Haiku (routine summaries, low cost)
  - **STANDARD**: Gemini Flash, Claude Sonnet (normal analysis)
  - **ADVANCED**: Gemini Pro, Claude Opus (complex patterns, exceptions)

```python
from ai_cost_optimizer import AIThresholdTrigger

trigger = AIThresholdTrigger(kpi_config)
model_tier = trigger.select_model_tier(
    complexity='routine',
    budget_tight=cost_manager.daily_spent > cost_manager.budget['daily_limit_usd'] * 0.8
)
# Use appropriate model based on tier
```

### 7. **Insight Caching**
- **Policy**: AI-generated insights for similar patterns are stored and reused
- **Implementation**: `AIInsightCache` stores insights keyed by pattern hash
- **Benefit**: Avoids repeated AI calls for same situation

```python
from ai_cost_optimizer import AIInsightCache

cache = AIInsightCache()
cache_key = cache.get_cache_key('work_order_ageing', 'high_deviation', '2026-01')

# Try to get from cache
cached = cache.get_cached_insight(cache_key)
if cached:
    insight = cached['insight']
    cache.record_cache_hit(cache_key)  # Track reuse
else:
    # Call AI if not cached
    insight = call_ai(...)
    cache.cache_insight(cache_key, insight)
```

### 8. **Sensitive Data Filtering**
- **Policy**: Confidential fields are masked or blocked before AI consumption
- **Implementation**: `SensitiveDataFilter` removes/masks sensitive columns
- **Protected Fields**:
  - Customer details, pricing, costs, margins
  - Internal formulas, passwords, API keys
  - Account numbers, SSNs, emails

```python
from ai_cost_optimizer import SensitiveDataFilter

filter = SensitiveDataFilter()

# Masks: customer_id, pricing, cost, etc.
# Blocks: internal_formula, password, api_key
safe_data = filter.filter_for_ai(raw_erp_data)
```

### 9. **Stateless AI Calls**
- **Policy**: Each AI request is independent, no memory of previous calls
- **Benefit**: Prevents unintended data carryover and reduces complexity
- **Implementation**: Each AI call gets full context in one request (no session state)

```python
# Each call is complete and independent
ai_response = call_ai(
    context='Complete summary included',
    data='Filtered data only',
    memory='None'  # Stateless
)
```

### 10. **Budget Caps and Alerts**
- **Policy**: Monthly/daily AI usage limits with alerts at thresholds
- **Implementation**: `AICostManager` tracks spending and enforces limits
- **Configuration**:

```json
{
  "aiBudget": {
    "dailyUsd": 20,
    "monthlyUsd": 500,
    "perCallUsd": 0.05,
    "alert_threshold_pct": 80
  }
}
```

```python
from ai_cost_optimizer import AICostManager

cost_mgr = AICostManager()

# Check if can afford call
can_afford, reason = cost_mgr.can_afford_ai_call(estimated_cost=0.03)

if can_afford:
    # Make AI call
    cost_mgr.log_ai_call('summary', 'gemini-flash', 0.03)
else:
    # Use fallback
    print(f"Cannot afford: {reason}")

# Check alerts
alerts = cost_mgr.get_budget_alerts()
for alert in alerts:
    print(f"{alert['severity']}: {alert['message']}")
```

### 11. **Graceful Fallback Mechanism**
- **Policy**: If AI budget exhausted, system continues with rule-based logic
- **Flow**:
  1. Attempt AI call
  2. If budget exceeded → generate rule-based summary instead
  3. Report still completes, just without AI insights

```python
def generate_kpi_summary(kpi_value, target, ai_available=True):
    # Try AI if available and budget allows
    if ai_available and cost_mgr.can_afford_ai_call(0.03)[0]:
        return call_ai_for_insight(kpi_value, target)
    
    # Fallback: rule-based summary
    return generate_rule_based_summary(kpi_value, target)
```

### 12. **Role-Based AI Access**
- **Policy**: AI-based report generation restricted to specific roles
- **Implementation**: `RoleBasedAIAccess` enforces role permissions
- **Default Roles**:
  - **admin**: Full AI access + budget override
  - **analyst**: AI access, no budget override
  - **viewer**: No AI access
  - **bot**: Full access for automated jobs

```python
from ai_cost_optimizer import RoleBasedAIAccess

rbac = RoleBasedAIAccess()

can_access, msg = rbac.can_access_ai(user_role='analyst')
if not can_access:
    print(f"Access denied: {msg}")

can_override = rbac.can_override_budget(user_role='admin')
```

---

## Configuration Example

Update `config/kpi_config.json`:

```json
{
  "version": "2026-01-06",
  "defaults": {
    "aiBudget": {
      "dailyUsd": 20,
      "monthlyUsd": 500,
      "perCallUsd": 0.05
    },
    "dataQuality": {
      "minCompleteness": 0.95,
      "maxAgeDays": 30
    }
  },
  "validation": {
    "deviationThreshold": 10,
    "minAIConfidence": 0.7
  },
  "testing": {
    "baselineComparisonTolerance": 10
  },
  "powerbi": {
    "enabled": true,
    "exportFormat": "csv",
    "refreshFrequency": "daily"
  }
}
```

---

## Implementation Flow

```
INPUT: Work Orders & Deliveries CSVs
   ↓
[1] DELTA PROCESSING
    └─ Detect: Has data changed since last run?
       ├─ No changes → Reuse cached report
       └─ Changes detected → Continue
   ↓
[2] DATA FILTERING
    └─ Remove sensitive fields before AI
   ↓
[3] RULE-BASED CALCULATION
    └─ Calculate KPIs using business rules
   ↓
[4] THRESHOLD CHECK
    └─ Does KPI deviation exceed threshold?
       ├─ No → Use rule-based summary
       └─ Yes → Proceed to AI
   ↓
[5] BUDGET & ROLE CHECK
    └─ Can afford? Is user authorized?
       ├─ No → Use rule-based fallback
       └─ Yes → Continue
   ↓
[6] AI INSIGHT GENERATION (with caching)
    ├─ Check insight cache
    │  ├─ Found → Reuse cached insight
    │  └─ Not found → Call AI model
    └─ Store result in cache
   ↓
[7] POWER BI EXPORT
    └─ Export aggregated KPIs (never raw data)
   ↓
OUTPUT: Report (CSV/PDF) with appropriate summaries
```

---

## Cost Optimization Results

By following this strategy, you can expect:

| Strategy | Potential Savings |
|----------|------------------|
| Derived data only (vs raw data) | 60-80% reduction in tokens |
| Delta processing (vs full reprocessing) | 70-90% fewer calls |
| Report caching (vs regenerating same period) | 100% for duplicate requests |
| Rule-first approach (vs AI for everything) | 85-95% of cases rule-based |
| Insight caching (vs fresh AI for each pattern) | 40-60% reduction |
| Model tiering (vs always using advanced models) | 70-85% cost reduction |
| **Combined Impact** | **95%+ cost reduction** |

---

## Files & Classes Reference

### Cost Management
- **`ai_cost_optimizer.py`**:
  - `AICostManager`: Budget tracking and enforcement
  - `AIThresholdTrigger`: When to invoke AI
  - `AIInsightCache`: Cache AI-generated insights
  - `SensitiveDataFilter`: Mask/block sensitive data
  - `RoleBasedAIAccess`: Role-based permissions

### Data Processing
- **`delta_processor.py`**:
  - `DeltaProcessor`: Track and process only changes
  - `ReportCache`: Cache reports by period/data-hash
  - `SmartReportGenerator`: Decide whether to regenerate

### Testing & Validation
- **`kpi_validation.py`**: Rule-based KPI validation
- **`test_logger.py`**: Test execution tracking
- **`testing_integration.py`**: Complete testing pipeline

### Power BI Export
- **`powerbi_exporter.py`**: Export aggregated data only

---

## Next Steps

1. **Integrate into `kpi_report.py`**: Add cost checks before AI calls
2. **Configure budgets**: Set `aiBudget` limits based on your needs
3. **Define sensitive fields**: Update `SensitiveDataFilter` config
4. **Test with mock data**: Run `testing_integration.py`
5. **Monitor costs**: Check `reports/ai_cost_logs/` for spending
6. **Export to Power BI**: Use `powerbi_exporter.py` for BI integration
