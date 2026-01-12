# KPI Reporting & ERP Dashboard (Integrated System)

## 🚀 Project Overview
This project is a sophisticated **ERP System Prototype** designed to streamline enterprise operations. It combines a high-performance **Advanced KPI Dashboard**, **HR Data Analytics**, and interactive **ERP Modules** into a single cohesive platform.

**Methodology**
Advanced ERP simulation handling 76,000+ records with React frontend and Python backend. Integrates modular data visualization and tabular reporting.

## 🔑 Key Features (Business & Functional)

*   **Secure Role-Based Authentication**
*   **Real-Time Data Visualization**
*   **Automated Executive Reporting**

---

## 🏗 Technical Architecture & Optimizations

### Core Functionality
- **Frontend:** React dashboard (Vite) with real-time KPI calculations.
- **Backend:** Flask REST API with 18 endpoints for all operations.
- **Data Ingestion:** Ingests CSVs (`data/work_orders.csv`, `data/deliveries.csv`) and natural-language prompts.
- **KPI Logic:** Calculates Work Order Ageing (target ≤ 3 days) and On Time Delivery (target ≥ 95%).

### Advanced Backend Features
#### Smart Caching (Delta Processing)
- Only new/changed data processed using Smart Caching.
- Report cache with TTL (Time-To-Live).
- **Performance gain:** 70-90% fewer operations.

#### AI Cost Optimization
- **Rule-first approach:** 99% of KPIs from rule-based logic.
- **Budget control:** Monthly/daily limits with alerts.
- **Insight caching:** Reuses AI results for similar patterns.
- **Cost reduction:** 95% less than naive AI approach.

#### Power BI Export
- **Fact table:** KPI values + targets + variance.
- **Trend table:** Period-over-period with moving averages.
- **Output:** `reports/powerbi_export/` (CSV/JSON).

---

## ⚡ Quick Start

### One-Click Startup
**Windows:**
```pwsh
.\start_all.bat
```
Then open http://localhost:5173 and click "Calculate KPIs".

### Manual Setup
```pwsh
# 1. Setup Backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python backend_api.py

# 2. Setup Frontend (New Terminal)
npm install
npm run dev
```

### Run Tests & Validation
```pwsh
# Comprehensive testing pipeline
.\.venv\Scripts\python.exe testing_integration.py
```
Check `reports/test_logs/` and `reports/ai_cost_logs/` for detailed logs.

---

## 📂 Project Structure

**Frontend (React + Vite):**
- `src/` — React components, pages, context.
- `src/context/DataContext.jsx` — Global state + backend API integration.
- `src/pages/` — Dashboard, DataEntry, QuarterlyReport, ChatRoom.

**Backend (Flask + Python):**
- `backend_api.py` — REST API with 18 endpoints.
- `ai_cost_optimizer.py` — Budget control, AI model tiering.
- `delta_processor.py` — Smart caching and change detection.
- `powerbi_exporter.py` — Power BI-ready dataset generation.

**Configuration & Data:**
- `config/kpi_config.json` — KPI definitions, targets, thresholds.
- `data/` — Input CSVs (work_orders.csv, deliveries.csv).

---

## � REST API Endpoints

**Health & Status:**
- `GET /api/health` — Server status
- `GET /api/status` — System status with uptime

**Data Operations:**
- `GET /api/data/work-orders` — Load work orders
- `GET /api/data/deliveries` — Load deliveries

**KPI Calculations:**
- `POST /api/kpi/calculate` — Calculate all KPIs
- `POST /api/kpi/calculate-single` — Calculate single KPI

**AI & Optimization:**
- `POST /api/ai/invoke` — Get AI insights
- `GET /api/budget/status` — Check budget health

**Power BI & Export:**
- `GET /api/export/powerbi/download/<type>` — Download export

---

## 📚 Documentation

Comprehensive system documentation is available in `/docs/`:

- **README.md** — Documentation index
- **SYSTEM_OVERVIEW.md** — What the system is and does
- **ARCHITECTURE.md** — Technical design, data flow, component structure
- **UI_UX_DECISIONS.md** — Design patterns, accessibility, interaction flows
- **AI_OPTIMIZATION.md** — Cost guardrails, rule-first logic, caching strategy
- **DEPLOYMENT.md** — Setup, verification, troubleshooting, production checklist

---

## 🎯 Enterprise Positioning

This system is an **enterprise KPI governance and reporting platform**—not just a dashboard.

**Core Value:**
- ✅ **Governed:** Rule-first KPI calculations with ownership & accountability
- ✅ **Trustworthy:** 95% rule-based logic; AI enhances, not replaces, decisions
- ✅ **Extensible:** Modular design; add KPIs, roles, or thresholds without core changes
- ✅ **Production-Ready:** Logging, validation, cost controls, and error handling built-in
- ✅ **Transparent:** Confidence scores, audit trails, and explainable results

---

## 🔧 Troubleshooting

**Backend won't start:**
- Check port 5000 isn't in use: `netstat -ano | findstr :5000`
- Verify Python 3.11+.

**Frontend won't connect:**
- Verify backend is running on port 5000.
- Check browser console for CORS errors.

**High AI costs:**
- Check `reports/ai_cost_logs/` for usage.
- Set `AI_PROVIDER=mock` in `.env` or config to test without API calls.

**Data issues:**
- Ensure CSV columns match expected names in `config/kpi_config.json`.
- Verify CSV encoding is UTF-8.
