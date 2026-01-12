# Data Flow Architecture

## End-to-End Data Journey

### 1. Data Ingestion Phase
```
CSV Files → Parser → Schema Validation → Normalized Records
```

**Inputs:**
- `work_orders.csv`: Order creation, status, completion dates
- `deliveries.csv`: Delivery dates, scheduled dates, statuses

**Outputs:**
- Validated records ready for processing
- Error log with schema mismatches

### 2. Change Detection Phase (Delta Processing)
```
New Records → Compare with Cache → Identify Deltas
```

**What happens:**
- Compare current data hash with previous hash
- Only process changed records
- Performance: 70-90% fewer operations

**Key files:**
- `delta_processor.py` — Implements change detection
- `reports/cache/` — Stores computation state

### 3. KPI Calculation Phase
```
Rules (JSON) + Data → Execute Rule Logic → KPI Values
```

**Rule Types:**
- **Count**: Simple row count with filter
- **Aggregate**: SUM, AVG, PERCENTAGE operations
- **Complex**: Multi-step calculations with dependencies

**Output:**
- KPI values with confidence scores
- Calculation metadata (records processed, timestamp, rule version)

### 4. Quality Scoring Phase
```
KPI Value + Data Quality Metrics → Confidence Score
```

**Factors:**
- Data completeness (% records)
- Rule success rate
- Temporal coverage

**Output:**
- Confidence: 95-98% (high trust)
- Low confidence alerts trigger review

### 5. Monitoring Display Phase
```
KPI + Status + Timestamp → Dashboard UI
```

**Shows:**
- Current KPI value
- Target vs. actual
- Trend indicator (↑ ↓ →)
- Last updated time

### 6. History & Timeline Phase
```
Calculation Events → Logged Events → Timeline View
```

**Events tracked:**
- KPI target changes
- Breach occurrences
- Resolution events

### 7. Report Generation Phase
```
Historical KPIs → Aggregations → Power BI Export
```

**Outputs:**
- Fact table: KPI values, targets, variance
- Trend table: Month-over-month changes
- Location: `reports/powerbi_export/`

## Performance Optimizations

| Optimization    | Impact              | Implementation       |
|----------------|-------------------|-------------------|
| Delta Processing | 70-90% reduction  | Compare data hashes |
| Report Caching | Cache TTL 1 hour  | `cache/reports/` |
| AI Budget Control | 95% cost reduction | Rule-first approach |
| Batch Processing | Parallel rule calc | ThreadPoolExecutor |

## Error Handling

**Graceful Degradation:**
1. Rule fails → Use fallback rule
2. Fallback fails → Return last known value with "stale" flag
3. No data → Return 0 with alert

**Logging:**
- All failures logged to `reports/logs/`
- Dashboard shows data freshness indicators
- AI budget alerts if exceeded

## Extending the Data Flow

To add a new KPI:
1. Define in `config/kpi_master.json`
2. Add rule in `config/kpi_rules.json`
3. Add ownership in `config/kpi_ownership.json`
4. Restart backend (hot-reload in development)
5. New KPI appears on dashboard automatically
