# System Architecture & Design

## ERP 6-Pillar Architecture

This system is built on **6 foundational pillars** that establish Oracle/IBM-grade discipline and ensure long-term maintainability:

### PILLAR 1: SYSTEM OF RECORD ✓
**Data Source of Truth**
- **Principle:** All business truth originates from CSV files (work_orders.csv, deliveries.csv)
- **Implementation:**
  - Delta processor checks for changes before recalculation (efficiency)
  - Sensitive data filtering masks PII during processing (compliance)
  - KPI calculations always read from latest CSV state (consistency)
  - No derived state persists outside calculation flow
- **Responsibility:** Data Governance Team
- **Files:** `data/work_orders.csv`, `data/deliveries.csv`, `data/inventory.csv`
- **Validation:** `backend_modules/data_validator.py` ensures schema compliance

---

### PILLAR 2: DOMAIN MODULES ✓
**Business Capability Organization**
```
OPERATIONS MODULE
├─ Owned by: Operations Manager
├─ Scope: Work order execution, ageing tracking, efficiency
├─ SoR: work_orders.csv
├─ API: GET /api/modules/operations/summary
└─ Key KPIs: Orders Processed, WO Ageing, Efficiency, Capacity

SALES MODULE
├─ Owned by: Sales Manager
├─ Scope: Delivery performance, OTD, fulfillment
├─ SoR: deliveries.csv
├─ API: GET /api/modules/sales/summary
└─ Key KPIs: OTD Rate, Fulfillment, Delivery Time

INVENTORY MODULE
├─ Owned by: Inventory Manager
├─ Scope: Stock levels, SKU availability, reorder points
├─ SoR: inventory.csv
├─ API: GET /api/modules/inventory/summary (merged demo)
└─ Key KPIs: Stock Availability, Low Stock Count, Critical Alerts

HCM MODULE
├─ Owned by: HR Manager
├─ Scope: Headcount, attrition, satisfaction, recruitment
├─ SoR: hr_data.csv
├─ API: GET /api/modules/hcm/summary
└─ Key KPIs: Headcount, Attrition Rate, Satisfaction Score
```

**Principles:**
- Each module owns its data domain completely
- Modules define their own KPI calculation rules
- No cross-module dependencies (loosely coupled)
- Extensibility: Custom rules in `config/kpi_config.json`

---

### PILLAR 3: GOVERNANCE & CONTROLS ✓
**Rules Enforcement & Compliance**
- **Threshold Triggers:** `AIThresholdTrigger` marks when human decision needed
  - Example: WO Ageing > 3 days → escalate to Operations Manager
  - Example: OTD < 95% → notify Sales Manager
- **Budget Controls:** `AICostManager` tracks AI call costs
  - Hard limit: $100/month (configurable in `kpi_config.json`)
  - Rate limiting: 50 AI requests/hour per user
- **Data Privacy:** `SensitiveDataFilter` masks PII before processing
- **Validation Rules:** `KPIValidator` enforces business logic
  - Delivery date must be > order date
  - Headcount cannot be negative
  - OTD cannot exceed 100%
- **Configuration:** All rules in `config/kpi_config.json` (NO hardcoded thresholds)
- **Audit Trail:** Cost logs, test logs, and timestamps on all operations

**Enforcement Points:**
```python
# Every KPI calculation flow:
1. Read from System of Record (Pillar 1)
2. Apply Governance Rules (Pillar 3) ← Data validation
3. Check Threshold Triggers (Pillar 3) ← Escalation logic
4. Route to Workflow (Pillar 4) if exception detected
5. Export for Reports (Pillar 5) if request made
6. Log for Extensibility (Pillar 6) for audit trail
```

---

### PILLAR 4: WORKFLOW MANAGEMENT ✓
**Process Notifications & Approvals**
- **State Machine:** `Open → Assigned → Approved → Closed`
- **Trigger Sources:** Any domain module can escalate (Pillar 2 → Pillar 4)
- **Routing:** Based on priority + KPI ownership rules
  - High priority WO breach → Operations Manager
  - High priority OTD breach → Sales Manager
  - Critical stock alert → Inventory Manager
- **Approval API:** `POST /api/modules/workflows/approve/<id>`
- **Frontend:** WorkflowInbox component at `/workflow/inbox`
- **Governance:** Rate limiting on approvals (prevent abuse)
- **Extensibility:** Custom approval workflows in config

**Example Flow:**
```
Operations Module (Pillar 2)
  ↓
Detects: WO Ageing = 4 days (exceeds 3-day threshold from Pillar 3)
  ↓
Creates Workflow (Pillar 4)
  {type: 'KPI Breach', kpi: 'WO Ageing', priority: 'high', 
   assignee: 'Operations Manager'}
  ↓
WorkflowInbox Component shows it
  ↓
Manager clicks "Approve"
  ↓
API updates state → Closed + Timestamp
  ↓
Event logged to audit trail (Pillar 6)
```

---

### PILLAR 5: REPORTING & ANALYTICS ✓
**Insights Separation (Reports vs. Dashboards)**

**REPORTS** (Formal, Auditable)
- Period-based (Monthly, Quarterly, Annual)
- Versioned & timestamped snapshots
- Exported to PDF/Excel for distribution
- API: `GET /api/modules/reporting/available-reports`
- Component: ReportingCenter at `/reports/center`
- Governance: Read-only, immutable

**DASHBOARDS** (Exploratory, Live)
- Real-time, current state (what's happening NOW)
- Interactive visualizations (Recharts charts)
- Filters by date range, module, metric
- Component: Dashboard at `/` with 40+ KPI cards

**Power BI Integration:**
- `PowerBIExporter` creates aggregated datasets
- Exports: `reports/powerbi_export/*.csv`
- BI tools connect to these CSVs (no direct API needed)
- Schema: fact tables + dimension tables

**Cache Layer:**
- `ReportCache` prevents expensive recalculations
- TTL: 1 hour (configurable)
- Invalidates on delta detection

---

### PILLAR 6: EXTENSIBILITY & CONFIGURATION ✓
**Future-Ready System Design**

**Single Source of Truth for Rules:** `config/kpi_config.json`
```json
{
  "kpis": {
    "work_order_ageing": {
      "calculation": "AVG(actual_end - actual_start)",
      "unit": "days",
      "threshold_warning": 2.5,
      "threshold_critical": 4.0,
      "owner": "Operations Manager",
      "escalation_enabled": true
    }
  },
  "defaults": {
    "aiBudget": 100,
    "reportCacheTTL": 3600,
    "roleBasedAccess": {...}
  }
}
```

**Configuration-Driven Behavior:**
- Add new KPI → Add entry to `kpi_config.json`
- Change threshold → Update JSON (no code change)
- Add new domain module → Create module + register in config
- Custom approval rules → Define in config `approval_workflows.json`

**Schema Versioning:**
- Version field in each config file
- Backward compatibility check on startup
- Migration functions for schema changes

**Validation System:**
- `SystemAdministration` module validates all configs
- API: `GET /api/modules/admin/config/validate`
- Returns: List of validation issues (if any)
- Prevents misconfiguration from breaking system

**Plugin Architecture (Ready):**
- New modules created by extending base `DomainModule` class
- Registration: Add to config `modules_registry.json`
- No changes to core system needed

**Cost Tracking & Monitoring:**
- AI cost logs: `reports/ai_cost_logs/*.json`
- Budget dashboard shows remaining balance
- Rate limiting prevents overspending
- Alerts when approaching limits

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         ERP 6-PILLAR SYSTEM                         │
│                          (Jan 2026 Build)                           │
└─────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────────┐
│ PILLAR 1: SYSTEM OF RECORD (Data Source of Truth)                │
├────────────────────────────────────────────────────────────────────┤
│ work_orders.csv ──┐                                                 │
│ deliveries.csv ───┼─→ Delta Processor (detect changes)             │
│ inventory.csv ────┤                                                 │
│                   └─→ KPI Calculations (read latest state)         │
│                   └─→ Validation (schema + rules)                  │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ↓
┌────────────────────────────────────────────────────────────────────┐
│ PILLAR 2: DOMAIN MODULES (Business Capabilities)                  │
├────────────────────────────────────────────────────────────────────┤
│ ┌──────────────┐  ┌──────────────┐  ┌──────────────┐               │
│ │ Operations   │  │   Sales      │  │ Inventory    │  ┌─────────┐  │
│ │ (WO Mgmt)    │  │ (Delivery)   │  │ (Stock)      │  │   HCM   │  │
│ └──────────────┘  └──────────────┘  └──────────────┘  └─────────┘  │
│                                                                      │
│ Each owns: Data + Calculations + Rules for their domain            │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ↓
┌────────────────────────────────────────────────────────────────────┐
│ PILLAR 3: GOVERNANCE & CONTROLS (Rules Enforcement)               │
├────────────────────────────────────────────────────────────────────┤
│ • Threshold Triggers (AI Threshold Trigger)                        │
│ • Rate Limiting (50 req/hour)                                      │
│ • Budget Guards (AICostManager, $100/mo limit)                    │
│ • Data Privacy (Sensitive Data Filter)                             │
│ • Validation Rules (KPI Validator)                                 │
│ • Escalation Rules (priority + domain owner)                       │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                    ┌──────┴──────┬──────────────┐
                    │             │              │
                    ↓             ↓              ↓
          If breach  If normal   If high prio
            found     values     (escalate)
                                  │
                                  ↓
┌────────────────────────────────────────────────────────────────────┐
│ PILLAR 4: WORKFLOWS (Approvals & State Management)                │
├────────────────────────────────────────────────────────────────────┤
│ State Machine: Open → Assigned → Approved → Closed                │
│ Notifications routed to: Domain Owner (based on config rules)      │
│ API: POST /api/modules/workflows/approve/<id>                      │
│ UI: WorkflowInbox component (/workflow/inbox)                      │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ↓
┌────────────────────────────────────────────────────────────────────┐
│ PILLAR 5: REPORTING & ANALYTICS (Insights)                        │
├────────────────────────────────────────────────────────────────────┤
│ ┌─────────────────────────┐    ┌───────────────────────────┐      │
│ │  Formal REPORTS         │    │   Live DASHBOARDS         │      │
│ │  (Period-based,         │    │   (Real-time,             │      │
│ │   Versioned, Auditable) │    │    Exploratory)           │      │
│ │                         │    │                           │      │
│ │  → PDF/Excel exports    │    │   → React Components      │      │
│ │  → Timestamp + Owner    │    │   → 40+ KPI Cards         │      │
│ │  → Read-only snapshots  │    │   → 20+ Charts            │      │
│ └─────────────────────────┘    └───────────────────────────┘      │
│                                                                      │
│  Power BI Integration: CSVs exported to BI tools                   │
│  Cache Layer: ReportCache (1hr TTL, delta invalidation)            │
└──────────────────────────┬──────────────────────────────────────────┘
                           │
                           ↓
┌────────────────────────────────────────────────────────────────────┐
│ PILLAR 6: EXTENSIBILITY & CONFIGURATION (Future Growth)           │
├────────────────────────────────────────────────────────────────────┤
│ Configuration Source: config/kpi_config.json                       │
│ • NO hardcoded thresholds (all in config)                          │
│ • SystemAdministration module validates configs                    │
│ • Plugin architecture ready for custom modules                     │
│ • Schema versioning for backward compatibility                     │
│ • Cost tracking & monitoring dashboard                             │
│ • Audit trail on all operations                                    │
└────────────────────────────────────────────────────────────────────┘

INTEGRATION FLOWS:
─────────────────
Pillar 1 → 2 → 3 → 4 → 5 → 6
 (Data)  (Domain) (Rules) (Notify) (Report) (Config)

Each pillar:
✓ Has clear ownership
✓ Enforces its responsibility
✓ Communicates with neighbors via defined APIs
✓ Is extensible without affecting others
✓ Is governed by Pillar 6 configuration
```

---

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         KPI REPORTING SYSTEM                        │
└─────────────────────────────────────────────────────────────────────┘

INPUT LAYER
───────────
   ├─ Work Orders CSV
   ├─ Deliveries CSV  
   └─ KPI Prompt Text

         ↓↓↓

PROCESSING PIPELINE
───────────────────

┌─────────────────┐
│  1. DELTA CHECK │  DeltaProcessor
│  (Hash Compare) │  → Data changed?
└────────┬────────┘
         │
         ├──→ NO CHANGE → REUSE CACHE ──┐
         │                               │
         └──→ CHANGE → CONTINUE          │
                        ↓                │
         ┌──────────────────────┐        │
         │  2. DATA FILTERING   │        │
         │  (Mask Sensitive)    │        │
         └──────────┬───────────┘        │
                    ↓                    │
         ┌──────────────────────┐        │
         │  3. DELTA PROCESSING │        │
         │  (Extract Changes)   │        │
         └──────────┬───────────┘        │
                    ↓                    │
         ┌──────────────────────┐        │
         │  4. RULE-BASED CALC  │        │
         │  (KPI Calculation)   │        │
         └──────────┬───────────┘        │
                    ↓                    │
         ┌──────────────────────┐        │
         │  5. THRESHOLD CHECK  │        │
         │  (AI Needed?)        │        │
         └──────────┬───────────┘        │
                    │                    │
         ┌──┴────────┴──┐                │
         │              │                │
      NO NEED        NEED AI             │
         │              │                │
         │          ┌─────────────────┐  │
         │          │  6. BUDGET CHK  │  │
         │          │  (Can Afford?)  │  │
         │          └────────┬────────┘  │
         │                   │           │
         │         ┌─────────┴─────────┐ │
         │         │                   │ │
         │      CAN'T              CAN  │
         │         │                │  │
         │         ↓                ↓  │
         │    ┌──────────────────────┐ │
         │    │  7. AI + CACHING     │ │
         │    │  (Gemini/Cache)      │ │
         │    └──────────┬───────────┘ │
         │               │             │
         └───────────────┼─────────────┘
                         ↓

VALIDATION & EXPORT LAYER
─────────────────────────

         ┌──────────────────────┐
         │  8. RULE VALIDATION  │  KPIValidator
         │  (Values OK?)        │
         └──────────┬───────────┘
                    ↓
         ┌──────────────────────┐
         │  9. TEST LOGGING     │  TestLogger
         │  (Track Results)     │
         └──────────┬───────────┘
                    ↓
         ┌──────────────────────┐
         │  10. POWERBI EXPORT  │  PowerBIExporter
         │  (Aggregated Data)   │
         └──────────┬───────────┘
                    ↓

OUTPUT LAYER
────────────
   ├─ CSV Report
   ├─ PDF Report
   ├─ Test Logs (JSON)
   ├─ Cost Logs (JSON)
   └─ Power BI Files (CSV/JSON)
       ├─ kpi_fact_table.csv
       ├─ kpi_trends.csv
       ├─ kpi_alerts.csv
       └─ dim_kpi.csv
```

---

## Module Dependencies

```
optimized_pipeline.py (ORCHESTRATOR)
├── ai_cost_optimizer.py
│   ├── AICostManager
│   ├── AIThresholdTrigger
│   ├── AIInsightCache
│   ├── SensitiveDataFilter
│   └── RoleBasedAIAccess
│
├── delta_processor.py
│   ├── DeltaProcessor
│   ├── ReportCache
│   └── SmartReportGenerator
│
├── kpi_validation.py
│   └── KPIValidator
│
├── test_logger.py
│   ├── TestLogger
│   └── TestStatus (enum)
│
└── powerbi_exporter.py
    └── PowerBIExporter

kpi_report.py (EXISTING - to be integrated)
├── (will import from above modules)
└── generate_report()
```

---

## Data Flow Diagram

```
┌──────────────────┐
│  Raw ERP Data    │
│  (Work Orders,   │
│   Deliveries)    │
└────────┬─────────┘
         │
         ↓ STAGE 1: DELTA DETECTION
    ┌────────────┐
    │ Calculate  │
    │ Hash of    │──→ Compare with
    │ Dataset    │    Last Hash
    └────────────┘
         │
    ┌────┴──────────────┐
    │                   │
NO CHANGE         CHANGE DETECTED
    │                   │
    │              ┌────┴──────┐
    │              │ Extract   │
    │              │ Changed   │
    │              │ Records   │
    │              └────┬──────┘
    │                   │
    │         ┌─────────┴──────────────┐
    │         │ Sensitive Data Filter  │
    │         │ (Remove/Mask Fields)   │
    │         └─────────┬──────────────┘
    │                   │
    │         ┌─────────┴──────────────┐
    │         │ Rule-Based KPI Calc    │
    │         │ (Fast, Deterministic)  │
    │         └─────────┬──────────────┘
    │                   │
    ├───────────────────┼────────────────┐
    │                   │                │
┌───┴────────┐   ┌──────┴────┐   ┌──────┴─────┐
│ Use Cache  │   │ Threshold │   │   To AI    │
│ Report     │   │ Check     │   │   (maybe)  │
│ (Instant)  │   │           │   │            │
└───┬────────┘   └──────┬────┘   └──────┬─────┘
    │                   │               │
    │          ┌────────┴────────┐      │
    │          │ Threshold in    │      │
    │          │ Budget? Yes.    │      │
    │          │ Auth? Yes.      │      │
    │          └────────┬────────┘      │
    │                   │               │
    │      ┌────────────┴──────────────┐
    │      │ Insight Cache Check       │
    │      │ (Avoid Repeat Calls)      │
    │      └────────┬───────────────────┘
    │             ├─ CACHED: Reuse
    │             └─ NOT: Call AI (Gemini/Ollama)
    │
    └──────────────┬─────────────────────┘
                   ↓
         ┌─────────────────────┐
         │  Combined Summary   │
         │  - Rule: Standard   │
         │  - AI: Exception    │
         │  - Fallback: Rules  │
         └─────────┬───────────┘
                   ↓
         ┌─────────────────────┐
         │  Rule Validation    │
         │  - No negative days │
         │  - % in 0-100       │
         │  - All KPIs present │
         │  - Confidence OK    │
         └─────────┬───────────┘
                   ↓
         ┌─────────────────────┐
         │  Comprehensive Test │
         │  & Logging          │
         └─────────┬───────────┘
                   ↓
         ┌─────────────────────┐
         │  Power BI Export    │
         │  - Fact Table       │
         │  - Trends           │
         │  - Alerts           │
         │  - Dimensions       │
         └─────────┬───────────┘
                   ↓
            ┌──────────────┐
            │  Final Report│
            │  CSV + PDF   │
            └──────────────┘
```

---

## Cost Control Flow

```
┌─────────────────────────────┐
│  AI DECISION CHECKPOINT      │
└────────────┬────────────────┘
             │
    ┌────────┴─────────────┬────────────┐
    │                      │            │
    ↓                      ↓            ↓
THRESHOLD               ROLE        BUDGET
CHECK                   CHECK       CHECK
(KPI                  (User        (Spend
 Deviation)           Auth)        Limit)
    │                      │            │
    └────────────┬─────────┴────────────┘
                 │
        ┌────────┴─────────┐
        │                  │
      ALL PASS          ANY FAIL
        │                  │
        ↓                  ↓
    CALL AI         USE RULES
    (Gemini)        (Fallback)
        │                  │
        └────────┬─────────┘
                 ↓
    ┌───────────────────────┐
    │  INSIGHT CACHING      │
    │  (Avoid Repeat Calls) │
    └───────┬───────────────┘
            │
        ┌───┴────┐
        │        │
      HIT    MISS
        │        │
        │        ↓
        │   Call AI
        │   (Expensive)
        │        │
        ↓        ↓
    ┌─────────────────┐
    │  Cache Result   │
    │  (For Later)    │
    └────────┬────────┘
             ↓
    ┌─────────────────┐
    │ Log Cost        │
    │ (Track Spend)   │
    └────────┬────────┘
             ↓
    ┌─────────────────┐
    │ Check Alerts    │
    │ (Budget %)      │
    └─────────────────┘
```

---

## Class Relationships

```
AIModel Tier Strategy
├── LIGHTWEIGHT
│   └─ Cost: $0.001-0.01 per call
│   └─ Suitable: Routine summaries
│   └─ Examples: Ollama, Claude Haiku
│
├── STANDARD
│   └─ Cost: $0.01-0.05 per call
│   └─ Suitable: Normal analysis
│   └─ Examples: Gemini Flash, Claude Sonnet
│
└── ADVANCED
    └─ Cost: $0.05-0.20 per call
    └─ Suitable: Complex patterns
    └─ Examples: Gemini Pro, Claude Opus


TestStatus Enum
├── PASSED (✓)
├── FAILED (✗)
├── FLAGGED (⚠)
├── SKIPPED (○)
└── ERROR (⚡)


RoleBasedAIAccess
├── admin
│   ├─ ai_access: TRUE
│   └─ budget_override: TRUE
│
├── analyst
│   ├─ ai_access: TRUE
│   └─ budget_override: FALSE
│
├── viewer
│   ├─ ai_access: FALSE
│   └─ budget_override: FALSE
│
└── bot
    ├─ ai_access: TRUE
    └─ budget_override: TRUE
```

---

## Configuration Hierarchy

```
kpi_config.json (Master Config)
├── version: "2026-01-06"
│
├── defaults
│   ├── aiBudget
│   │   ├── dailyUsd: 20
│   │   ├── monthlyUsd: 500
│   │   ├── perCallUsd: 0.05
│   │   └── alertThresholdPct: 80
│   │
│   └── dataQuality
│       ├── minCompleteness: 0.95
│       └── maxAgeDays: 30
│
├── validation
│   ├── deviationThreshold: 10    ← Controls AI triggering
│   ├── minAIConfidence: 0.7
│   ├── maxNegativeDays: 0
│   └── percentageRangeMin/Max: 0/100
│
├── testing
│   ├── sampleValidationSize: 5
│   ├── baselineComparisonTolerance: 10
│   └── exceptionReviewTriggers: [...]
│
├── powerbi
│   ├── enabled: true
│   ├── exportFormat: "csv"
│   └── refreshFrequency: "daily"
│
├── datasets
│   ├── work_orders
│   │   ├── path: "..."
│   │   ├── primaryKey: "work_order_number"
│   │   └── dateFields: [...]
│   └── sales_orders
│
└── kpis
    ├── [KPI 1: work_order_ageing]
    │   ├── id: "work_order_ageing"
    │   ├── name: "Work Order Ageing"
    │   ├── uom: "days"
    │   ├── target: { operator: "<=", value: 3 }
    │   └── ai:
    │       ├── enabled: true
    │       ├── trigger: "exceptions_only"
    │       └── promptTemplate: "..."
    │
    └── [KPI 2: on_time_delivery]
        └── ...
```

---

## State Management

```
Delta State (.delta_state/)
├── delta_state.json
│   ├── last_processed: "2026-01-06T10:30:00"
│   ├── datasets
│   │   ├── work_orders
│   │   │   ├── hash: "abc123..."
│   │   │   ├── processed_ids: [...]
│   │   │   ├── record_count: 100
│   │   │   └── last_processed: "..."
│   │   └── deliveries
│   └── records_processed: 220

Report Cache (.report_cache/)
├── cache_index.json
│   └── reports
│       ├── <hash_2026-01>
│       │   ├── period: "2026-01"
│       │   ├── frequency: "monthly"
│       │   ├── report_file: "..."
│       │   ├── created_at: "..."
│       │   └── file_size_kb: 45.2
│       └── ...
│
└── report_<hash>.json (cached reports)

AI Cache (ai_cache/)
├── <cache_key_1>.json
│   ├── cache_key: "abc123"
│   ├── insight: "AI-generated text..."
│   ├── created_at: "2026-01-06T10:15:00"
│   ├── hits: 3
│   └── metadata: {...}
└── <cache_key_2>.json

Cost Logs (ai_cost_logs/)
├── usage_202601.json (monthly summary)
├── daily_20260106.jsonl (daily calls)
└── test_execution.log
```

---

## Security & Compliance

```
Data Flow Security
──────────────────

Raw Data (ERP)
     ↓
SENSITIVE DATA FILTER
├─ Remove: customer_id, pricing, cost, revenue
├─ Block: internal_formula, api_key, password
└─ Keep: aggregated KPIs only
     ↓
Filtered Data (Safe)
     ↓
STATELESS AI CALL
├─ No memory between calls
├─ No session state
├─ No data carryover
└─ Single request completion
     ↓
AI Response (Insight only)
     ↓
VALIDATION & LOGGING
├─ Test all outputs
├─ Log all decisions
├─ Track confidence
└─ Record exceptions


Access Control
──────────────

User Request
     ↓
ROLE CHECK (RoleBasedAIAccess)
├─ Admin: ✓ Access, ✓ Budget Override
├─ Analyst: ✓ Access, ✗ Budget Override
├─ Viewer: ✗ Access
└─ Bot: ✓ Access, ✓ Budget Override
     ↓
Allowed / Denied
```

---

## Performance Characteristics

```
OPERATION                    TIME        COST        FREQUENCY
────────────────────────────────────────────────────────────
Hash calculation             50ms        $0          Every run
Cache lookup                 10ms        $0          Every run
Delta detection              100ms       $0          Every run
Data filtering               200ms       $0          Per delta
Rule-based KPI calc          500ms       $0          Per report
Threshold check              50ms        $0          Per KPI
Cache check (insight)        10ms        $0          Per KPI
AI call (Gemini)            2-3s        $0.02-0.05   When needed
Insight caching             50ms        $0          Per insight
Validation                  300ms       $0          Per report
Power BI export             1-2s        $0          Per report
────────────────────────────────────────────────────────────

TOTAL WITHOUT AI:            ~1-2s       $0          
TOTAL WITH AI (1 call):      ~4-5s       $0.02-0.05

COST REDUCTION:
─────────────
Strategy              Reduction    Typical Impact
Delta processing      70-90%       Process 10% of data
Report caching        100%         Reuse identical reports
Insight caching       40-60%       Reuse patterns
Rule-first           85-95%        Most cases rule-based
Model tiering         70-85%        Use lightweight models
───────────────────────────────────
COMBINED              95%+         Near-zero recurring cost
```

---

## Deployment Architecture

```
DEVELOPMENT
────────────
┌─────────────────────┐
│  Workspace          │
│  ├─ Source files    │
│  ├─ Config files    │
│  └─ Test data       │
└─────────────────────┘


PRODUCTION
──────────
┌──────────────────────┐
│ Scheduler (optional) │  Run nightly
│ ├─ check cache       │
│ ├─ process delta     │
│ └─ export to Power BI│
└──────────────────────┘
         ↓
┌──────────────────────┐
│ Application          │
│ ├─ kpi_report.py     │  Core logic
│ ├─ (with optimized   │
│ │  modules imported) │
│ └─ kpi_poller.py     │  Watch mode
└──────────────────────┘
         ↓
┌──────────────────────┐
│ Data Storage         │
│ ├─ reports/          │  Cache, logs
│ ├─ ai_cost_logs/     │  Cost tracking
│ └─ powerbi_export/   │  BI datasets
└──────────────────────┘
         ↓
┌──────────────────────┐
│ External Services    │
│ ├─ Gemini API        │  AI (when needed)
│ ├─ Ollama (optional) │  Local AI
│ └─ Power BI Service  │  Dashboards
└──────────────────────┘
```

---

## Testing Strategy

```
TEST PYRAMID
────────────

          ▲
         ╱ ╲  Unit Tests
        ╱   ╲  (Validation Rules)
       ╱     ╲
      ╱───────╲
     ╱ 40-50% ╲
    ╱---------────────╲
   ╱  Integration      ╲ Tests
  ╱   Tests 30-40%     ╲  (Pipeline stages)
 ╱──────────────────────╲
╱  E2E Tests 10-20%      ╲  Complete workflows
╱────────────────────────╲
└─────────────────────────┘

TESTING PHASES
──────────────
Phase 1: Rule Validation        ← All reports
Phase 2: Baseline Comparison    ← Sample reports
Phase 3: Sample Manual Check    ← ~5 samples per month
Phase 4: Exception Review       ← Flagged items only
Phase 5: Test Logging           ← All results tracked

RESULT: High confidence with minimal manual review
```

---

## Monitoring & Alerts

```
MONITORING METRICS
──────────────────

✓ Cost Metrics
  - Daily spend
  - Monthly spend
  - % of budget used
  - Alert at 80%, 95%

✓ Data Metrics
  - Records processed
  - Cache hit rate
  - Delta % (new records)
  - Data freshness

✓ AI Metrics
  - API calls made
  - Cache hits vs misses
  - Avg cost per call
  - Model distribution

✓ Quality Metrics
  - Tests passed
  - Tests failed
  - Validation pass rate
  - Confidence avg

✓ Performance Metrics
  - Report generation time
  - API response time
  - Cache lookup time
  - Export duration
```

---

This architecture ensures:
✅ **Cost-effective** AI usage (95%+ savings)
✅ **Secure** data handling (no raw data to AI)
✅ **Efficient** processing (delta-based, cached)
✅ **Reliable** validation (rule-based + testing)
✅ **Observable** operations (comprehensive logging)
✅ **Scalable** design (modular, configurable)
