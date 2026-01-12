# Documentation Index

Welcome to the KPI Dashboard system documentation. Choose a topic below:

## 📖 Core Documentation

- **[SYSTEM_OVERVIEW.md](SYSTEM_OVERVIEW.md)** — What the system is, key features, and user roles
- **[ARCHITECTURE.md](ARCHITECTURE.md)** — Technical design, data flow, backend + frontend structure
- **[UI_UX_DECISIONS.md](UI_UX_DECISIONS.md)** — Design patterns, accessibility, interaction flows, color system
- **[AI_OPTIMIZATION.md](AI_OPTIMIZATION.md)** — Cost guardrails, rule-first logic, AI thresholds, caching strategy
- **[DEPLOYMENT.md](DEPLOYMENT.md)** — Setup instructions, verification, troubleshooting, production checklist

## Quick Links

- **GitHub:** See `/backend_api.py` for API endpoint documentation
- **Config:** See `/config/kpi_config.json` for KPI definitions and targets
- **Main README:** [../README.md](../README.md) for quick start

## Architecture at a Glance

```
Frontend (React + Vite)          Backend (Flask + Python)
├─ Dashboard (real-time KPIs)    ├─ REST API (18 endpoints)
├─ Reports (monthly/quarterly)   ├─ AI Cost Optimizer
├─ Decision Readiness            ├─ Delta Processor (caching)
├─ Operational Assistant         ├─ Power BI Exporter
└─ HR & Team Chat               └─ KPI Validator
```

## Common Tasks

- **Add a new KPI:** Edit `/config/kpi_config.json`, add endpoint to `backend_api.py`
- **Customize thresholds:** Update `/config/kpi_config.json` target values
- **Deploy to production:** Follow [DEPLOYMENT.md](DEPLOYMENT.md)
- **Debug cost issues:** Check `/reports/ai_cost_logs/` for AI usage patterns
- **Extend the assistant:** Edit `/src/services/assistantService.js` rules

---

Last updated: January 12, 2026
