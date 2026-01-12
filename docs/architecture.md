# Technical Architecture

## System Design

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React)                         │
├─────────────────────────────────────────────────────────────────┤
│  Dashboard (KPIs) │ Reports │ Decision Readiness │ Assistant     │
│  ─────────────────────────────────────────────────────────────  │
│  DataContext (state management)                                  │
│  useData() hook for all components                               │
└─────────────────────────────────────────────────────────────────┘
                              ↕ HTTP
┌─────────────────────────────────────────────────────────────────┐
│                      BACKEND (Flask API)                         │
├─────────────────────────────────────────────────────────────────┤
│  Health             Data              KPI               Assistant │
│  /api/health        /api/data/*       /api/kpi/*        /api/chat/*
│  ─────────────────────────────────────────────────────────────   │
│  Core Systems:                                                    │
│  • AI Cost Optimizer (budget control, rate limiting)            │
│  • Delta Processor (caching, change detection)                  │
│  • KPI Validator (data quality, rule enforcement)               │
│  • Power BI Exporter (dataset generation)                       │
└─────────────────────────────────────────────────────────────────┘
                              ↕ File I/O
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER (CSV + JSON)                     │
├─────────────────────────────────────────────────────────────────┤
│  data/                    config/              reports/          │
│  ├─ work_orders.csv      ├─ kpi_config.json   ├─ exports/       │
│  ├─ deliveries.csv       └─ decision_tables/  └─ logs/          │
│  └─ backup/                                                      │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow

### 1. KPI Calculation Flow
```
User clicks "Calculate KPIs"
          ↓
DataContext calls /api/kpi/calculate
          ↓
Backend loads CSV data
          ↓
Delta Processor checks for changes (smart caching)
          ↓
KPI Validator applies rules:
  - Validate column names
  - Calculate derived metrics (OTD, ageing)
  - Compare to thresholds
          ↓
AI Cost Manager decides:
  - Use rule-based result? → Return immediately
  - Invoke AI? → Check budget, rate limit
  - Cache hit? → Reuse previous result
          ↓
Response sent to frontend with:
  - KPI values + targets + variance
  - Calculated at timestamp
  - Data freshness indicator
```

### 2. Assistant Query Flow
```
User types message or clicks suggestion pill
          ↓
AssistantService.getAssistantResponse() called
          ↓
Check shouldCallAI():
  - Pattern matching against rule keywords
  - If match found → getRuleResponse() (instant, free)
  - Else → callAI() (with rate limiting & context)
          ↓
Rule-based response (80% of queries):
  - Return instant explanation
  - Include action buttons for navigation
          ↓
AI response (20% of queries):
  - Inject context (quarter, alerts, lastSync)
  - Call /api/chat/assistant with structured prompt
  - Parse response for suggested actions
          ↓
Display message with actions
```

## Core Endpoints

### Health & Status
- `GET /api/health` — Server heartbeat (200 if OK)
- `GET /api/health/system` — Detailed system health with alerts

### Data Operations
- `GET /api/data/work-orders` — Load work orders CSV
- `GET /api/data/deliveries` — Load deliveries CSV

### KPI Calculations
- `POST /api/kpi/calculate` — Calculate all KPIs
- `POST /api/kpi/calculate-single` — Calculate one KPI

### AI & Assistant
- `POST /api/chat/assistant` — AI response with context injection
- `POST /api/chat/summarize` — Summarize session for context retention
- `GET /api/exceptions` — Current KPI exceptions (breaches)

### Governance & Export
- `GET /api/governance/master` — KPI definitions
- `GET /api/governance/ownership` — Department ownership
- `GET /api/governance/rules` — Calculation rules
- `GET /api/export/powerbi/download/<type>` — Power BI dataset

## Frontend Architecture

### Component Hierarchy
```
App (ErrorBoundary + Layout)
├── Header (with server status badge)
├── Sidebar (navigation)
└── Main Content
    ├── Dashboard
    │   ├── QuarterlyKPIs
    │   ├── MonthlySummary
    │   └── Charts
    ├── KPIGovernance (Decision Readiness)
    │   ├── DecisionReadinessPanel
    │   ├── KPICoverageTable
    │   └── OwnershipGrid
    ├── QuarterlyReport
    │   ├── PDFExport functionality
    │   └── MonthlyBreakdown
    ├── ChatRoom (Operational Assistant)
    │   ├── ContextSummary
    │   ├── SuggestionPills
    │   ├── MessageWindow
    │   └── AssistantInput
    └── HR & Employees
```

### State Management (React Context)
```
DataContext
├── workOrders: WO[] (all work orders)
├── deliveries: Delivery[] (all deliveries)
├── userRole: 'admin' | 'manager' | 'analyst' | 'viewer'
├── selectedQuarter: 'Q1' | 'Q2' | 'Q3' | 'Q4'
├── selectedYear: number
└── methods:
    ├── fetchWorkOrders()
    ├── fetchDeliveries()
    ├── calculateKPIs()
    ├── generateReport()
    └── exportToPDF()
```

### Assistant Service
```
assistantService.js
├── getRuleResponse(query, context) → Instant answer
├── callAI(query, context) → AI with context injection
├── shouldCallAI(query) → Pattern matching
├── getAssistantResponse(query, context) → Main entry point
└── summarizeSession(messages) → Extract decisions & actions
```

## Backend Architecture

### AI Cost Optimization
```
AICostManager
├── Track daily/monthly AI usage
├── Enforce budget limits
├── Alert when threshold exceeded
├── Log all AI invocations
└── Provide cost reports

AIThresholdTrigger
├── Define when to invoke AI
├── Rule-based trigger logic
├── Prevent unnecessary AI calls
└── Cache results for reuse

SensitiveDataFilter
├── Mask PII before AI processing
├── Maintain audit trail
└── Comply with privacy regulations
```

### Smart Caching
```
DeltaProcessor
├── Detect only changed records
├── Process incrementally
├── Cache report results
├── TTL-based expiration
└── Improve response time by 70-90%

ReportCache
├── Cache quarterly reports
├── Cache monthly breakdowns
├── Timestamp for freshness
└── Invalidate on data change
```

### Data Validation
```
KPIValidator
├── Validate CSV structure
├── Check required columns
├── Enforce data types
├── Calculate derived metrics
├── Report validation errors
└── Provide data completeness %
```

## Configuration

### `/config/kpi_config.json`
```json
{
  "kpis": {
    "otd": {
      "name": "On-Time Delivery",
      "calculation": "on_time_count / total_count * 100",
      "target": 95,
      "unit": "%",
      "severity": "critical"
    },
    "wo_ageing": {
      "name": "Work Order Ageing",
      "calculation": "avg(delivery_date - creation_date)",
      "target": 2,
      "unit": "days",
      "severity": "warning"
    }
  },
  "defaults": {
    "aiBudget": 100,
    "cacheExpiry": 3600
  }
}
```

## Performance Optimizations

1. **Delta Processing:** Only new/changed records → 70-90% fewer operations
2. **Report Caching:** TTL-based cache for reports → Instant access for repeated queries
3. **Rule-First AI:** 99% handled locally → 95% cost reduction
4. **Smart Indexing:** CSV → Pandas DataFrame → Indexed queries
5. **Lazy Loading:** Components load data on demand

## Security

- **CORS:** Only allow localhost and trusted origins
- **Rate Limiting:** 50 AI requests/hour per user
- **Data Filtering:** Mask PII before AI processing
- **Role-Based Access:** Enforce permissions in backend
- **Audit Trail:** Log all AI invocations and data access

---

Next: Read [UI_UX_DECISIONS.md](UI_UX_DECISIONS.md) for design rationale.
              (Cache Results) → Report Generation
```

## Technology Stack

| Layer      | Technology                |
|-----------|--------------------------|
| Frontend  | React 19 + Vite + Tailwind CSS |
| Backend   | Flask + Python 3.11     |
| Data Store | CSV files (scalable to DB) |
| Cache     | In-memory (Redis-ready)  |
| Export    | JSON/CSV (Power BI ready) |

## Key Design Principles

1. **Rule-First**: Business logic defined declaratively
2. **Cost-Conscious**: AI invoked only when needed
3. **Auditable**: Every calculation logged with timestamp and rule used
4. **Extensible**: New KPIs added via JSON config, not code changes
5. **Resilient**: Graceful degradation, fallback rules for failures
