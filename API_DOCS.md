# Backend API Documentation

Complete API reference for the KPI Work Order System backend.

## Base URL

```
http://localhost:5000/api
```

## Authentication

Currently no authentication. For production, implement JWT tokens.

---

## 📊 Endpoints Reference

### Health & Status

#### Health Check
```http
GET /api/health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-01-15T10:30:00",
  "version": "1.0",
  "environment": "development"
}
```

#### System Status
```http
GET /api/status
```

**Response:**
```json
{
  "system": {
    "timestamp": "2026-01-15T10:30:00",
    "uptime": "running"
  },
  "budget": {
    "monthly_limit_usd": 100,
    "monthly_spent": 15.50,
    "remaining": 84.50,
    "daily_limit_usd": 5,
    "today_spent": 2.30
  },
  "cache": {
    "total_entries": 5,
    "cache_size_mb": 2.3,
    "hit_rate": 0.65
  },
  "alerts": [
    {
      "type": "warning",
      "message": "Approaching 50% of monthly budget"
    }
  ]
}
```

---

### Configuration

#### Get KPI Configuration
```http
GET /api/config/kpi
```

**Response:**
```json
{
  "kpis": [
    {
      "id": "work_order_ageing",
      "name": "Work Order Ageing (days)",
      "source": "work_orders",
      "target": {
        "operator": "<=",
        "value": 3
      },
      "aiThreshold": 0.2,
      "aiEnabled": true
    },
    {
      "id": "on_time_delivery",
      "name": "On Time Delivery (%)",
      "source": "sales_orders",
      "target": {
        "operator": ">=",
        "value": 95
      },
      "aiThreshold": 0.1,
      "aiEnabled": false
    }
  ],
  "defaults": {
    "aiBudget": {
      "monthly_limit_usd": 100,
      "daily_limit_usd": 5
    }
  }
}
```

#### Get Validation Configuration
```http
GET /api/config/validation
```

**Response:**
```json
{
  "requireBaselineComparison": true,
  "minConfidenceForAI": 0.85,
  "samplingRate": 0.1,
  "allowSensitiveData": false
}
```

#### Get Testing Configuration
```http
GET /api/config/testing
```

**Response:**
```json
{
  "enableAutomatedValidation": true,
  "enableExceptionReview": true,
  "enableSampleValidation": true,
  "sampleSize": 30,
  "phases": ["baseline", "sample", "rules", "exception", "logging"]
}
```

---

### Data Access

#### Load Work Orders
```http
GET /api/data/work-orders
```

**Response:**
```json
{
  "data": [
    {
      "id": "WO-001",
      "description": "Install Equipment",
      "actual_start_date": "2026-01-10",
      "actual_end_date": "2026-01-15",
      "status": "completed"
    },
    {
      "id": "WO-002",
      "description": "Maintenance",
      "actual_start_date": "2026-01-12",
      "actual_end_date": "2026-01-18",
      "status": "in_progress"
    }
  ],
  "count": 2,
  "columns": ["id", "description", "actual_start_date", "actual_end_date", "status"]
}
```

#### Load Deliveries
```http
GET /api/data/deliveries
```

**Response:**
```json
{
  "data": [
    {
      "order_id": "SO-001",
      "delivery_date": "2026-01-15",
      "actual_delivery_date": "2026-01-15",
      "quantity": 100,
      "status": "delivered"
    }
  ],
  "count": 1,
  "columns": ["order_id", "delivery_date", "actual_delivery_date", "quantity", "status"]
}
```

---

### KPI Calculation

#### Calculate KPIs
```http
POST /api/kpi/calculate
Content-Type: application/json

{
  "workOrders": [...],
  "deliveries": [...],
  "period": "2026-01",
  "frequency": "monthly"
}
```

**Response:**
```json
{
  "source": "calculated",
  "period": "2026-01",
  "frequency": "monthly",
  "kpis": {
    "work_order_ageing": 3.2,
    "on_time_delivery": 92.5
  },
  "validation": {
    "checks": [
      {
        "name": "no_negative_days",
        "status": "passed"
      },
      {
        "name": "percentage_range",
        "status": "passed"
      }
    ],
    "overall_status": "passed",
    "requires_review": false
  },
  "timestamp": "2026-01-15T10:30:00"
}
```

---

### AI & Cost Control

#### Check if AI Should Be Invoked
```http
POST /api/ai/should-invoke
Content-Type: application/json

{
  "kpiId": "work_order_ageing",
  "value": 5.2,
  "userRole": "analyst"
}
```

**Response:**
```json
{
  "kpiId": "work_order_ageing",
  "value": 5.2,
  "shouldInvoke": true,
  "thresholdReason": "Value exceeds threshold by 73%",
  "budgetReason": "Budget available",
  "budgetAvailable": true,
  "remainingBudget": 84.50
}
```

#### Get Budget Status
```http
GET /api/budget/status
```

**Response:**
```json
{
  "budget": {
    "monthly_limit_usd": 100,
    "monthly_spent": 15.50,
    "remaining": 84.50,
    "daily_limit_usd": 5,
    "today_spent": 2.30,
    "percent_used": 15.5,
    "days_in_month": 31,
    "avg_daily_spend": 0.5
  },
  "alerts": [
    {
      "type": "info",
      "message": "Using $0.50/day average, budget will last 169 days"
    }
  ],
  "timestamp": "2026-01-15T10:30:00"
}
```

#### Log AI API Call
```http
POST /api/budget/log-call
Content-Type: application/json

{
  "callType": "kpi_insight",
  "model": "gemini-1.5-flash",
  "estimatedCost": 0.02,
  "tokensUsed": 150
}
```

**Response:**
```json
{
  "logged": true,
  "currentSpent": 15.52,
  "remaining": 84.48,
  "alerts": []
}
```

---

### Validation & Testing

#### Validate Single KPI
```http
POST /api/validate/kpi
Content-Type: application/json

{
  "kpiId": "work_order_ageing",
  "value": 2.8,
  "period": "2026-01",
  "target": {
    "operator": "<=",
    "value": 3
  }
}
```

**Response:**
```json
{
  "checks": [
    {
      "name": "no_negative_days",
      "status": "passed"
    }
  ],
  "overall_status": "passed",
  "requires_review": false,
  "messages": []
}
```

#### Validate Complete Report
```http
POST /api/validate/report
Content-Type: application/json

{
  "period": "2026-01",
  "kpis": {
    "work_order_ageing": {
      "value": 2.8
    },
    "on_time_delivery": {
      "value": 95.5
    }
  },
  "aiGenerated": false
}
```

**Response:**
```json
{
  "checks": [
    {
      "name": "no_negative_days",
      "status": "passed"
    },
    {
      "name": "percentage_range",
      "status": "passed"
    },
    {
      "name": "required_kpis",
      "status": "passed"
    }
  ],
  "overall_status": "passed",
  "requires_review": false,
  "flagged_items": [],
  "messages": []
}
```

---

### Power BI Export

#### Get Power BI Export Status
```http
GET /api/export/powerbi/status
```

**Response:**
```json
{
  "exportLocation": "reports/powerbi_export",
  "files": [
    "kpi_fact_table.csv",
    "kpi_trends.csv",
    "kpi_alerts.csv",
    "dim_kpi.csv",
    "metadata.json"
  ],
  "fileCount": 5,
  "cacheStats": {
    "total_entries": 5,
    "cache_size_mb": 2.3
  }
}
```

#### Download Power BI File
```http
GET /api/export/powerbi/download/fact_table
```

**Query Parameters:**
- `file_type`: `fact_table`, `trends`, `alerts`, `dimensions`

**Response:** CSV file download

---

### Cache Management

#### Get Cache Status
```http
GET /api/cache/status
```

**Response:**
```json
{
  "cache": {
    "total_entries": 5,
    "cache_size_mb": 2.3,
    "hit_rate": 0.65,
    "entries": [
      {
        "period": "2026-01",
        "data_hash": "abc123def456",
        "created": "2026-01-15T10:00:00",
        "hits": 3
      }
    ]
  },
  "timestamp": "2026-01-15T10:30:00"
}
```

#### Clear Old Cache
```http
POST /api/cache/clear
Content-Type: application/json

{
  "maxAgeHours": 72
}
```

**Response:**
```json
{
  "removed": 2,
  "message": "Removed 2 cache entries older than 72 hours"
}
```

---

### Logs & Testing

#### Get Test Logs
```http
GET /api/logs/test
```

**Response:**
```json
{
  "logs": {
    "session_abc123.json": {
      "session_id": "abc123",
      "session_name": "Daily KPI Run",
      "timestamp_start": "2026-01-15T10:00:00",
      "total_tests": 30,
      "passed": 28,
      "failed": 1,
      "flagged": 1,
      "pass_rate": 0.93
    }
  },
  "directory": "reports/test_logs"
}
```

#### Get Cost Logs
```http
GET /api/logs/cost
```

**Response:**
```json
{
  "logs": {
    "2026-01-15.json": {
      "date": "2026-01-15",
      "calls": [
        {
          "timestamp": "2026-01-15T10:30:00",
          "type": "kpi_insight",
          "model": "gemini-1.5-flash",
          "tokens": 150,
          "estimated_cost": 0.02
        }
      ],
      "total_cost": 0.05,
      "total_calls": 3
    }
  },
  "directory": "reports/ai_cost_logs"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "error": "Invalid request parameters"
}
```

### 404 Not Found
```json
{
  "error": "Endpoint not found"
}
```

### 500 Server Error
```json
{
  "error": "Internal server error"
}
```

---

## Rate Limiting (Future)

Currently not implemented. For production:
- Implement rate limiting per IP
- Implement per-user quotas
- Add request queuing for expensive operations

---

## Versioning

Current API version: **1.0**

Future: Consider `/api/v2/` structure for backward compatibility

---

## CORS Configuration

**Allowed Origins:** `*` (development only)

**Allowed Methods:** `GET`, `POST`, `OPTIONS`

**Allowed Headers:** `Content-Type`

For production, restrict to specific domains:
```javascript
CORS(app, resources={
    r"/api/*": {
        "origins": ["https://yourdomain.com"],
        "methods": ["GET", "POST"],
        "allow_headers": ["Content-Type"]
    }
})
```

---

## Examples

### Complete KPI Calculation Workflow

```bash
# 1. Get config
curl http://localhost:5000/api/config/kpi

# 2. Load data
curl http://localhost:5000/api/data/work-orders
curl http://localhost:5000/api/data/deliveries

# 3. Calculate KPIs
curl -X POST http://localhost:5000/api/kpi/calculate \
  -H "Content-Type: application/json" \
  -d '{
    "workOrders": [...],
    "deliveries": [...],
    "period": "2026-01",
    "frequency": "monthly"
  }'

# 4. Validate results
curl -X POST http://localhost:5000/api/validate/report \
  -H "Content-Type: application/json" \
  -d '{
    "period": "2026-01",
    "kpis": {...},
    "aiGenerated": false
  }'

# 5. Check budget
curl http://localhost:5000/api/budget/status

# 6. Export for Power BI
curl http://localhost:5000/api/export/powerbi/download/fact_table > fact_table.csv
```

---

## Frontend Integration

### Using in React Components

```javascript
import { useData } from '../context/DataContext';

function MyComponent() {
  const { 
    calculateKPIs, 
    validateReport, 
    shouldInvokeAI,
    budgetStatus,
    backendConnected 
  } = useData();

  const handleCalculate = async () => {
    const result = await calculateKPIs('2026-01', 'monthly');
    console.log(result.kpis);
  };

  if (!backendConnected) {
    return <div>Backend not available</div>;
  }

  return (
    <div>
      <button onClick={handleCalculate}>Calculate KPIs</button>
      <p>Budget: ${budgetStatus?.monthly_spent} / ${budgetStatus?.monthly_limit_usd}</p>
    </div>
  );
}
```

---

**Last Updated:** 2026-01-15  
**Version:** 1.0  
**Status:** Production Ready
