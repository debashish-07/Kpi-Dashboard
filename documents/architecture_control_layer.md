# KPI Control Layer Blueprint

This outline shows how to reduce coding effort and keep AI usage controlled by moving behavior into config and decision tables.

## Layers
- Ingestion: load CSVs or API data declared in config/datasets.
- Core rules: calculate KPIs from config/kpis and evaluate targets.
- Decision tables: config/decision_tables drive allow/deny/throttle for AI.
- AI control layer: single gateway that strips PII, enforces budget, and logs.
- Templates: prompts/reports/chart layouts parameterized and cached.
- Feedback: user corrections and KPI misses stored to refine rules and prompts without retraining.

## Config artifacts
- KPI metadata: see config/kpi_config.json (targets, sources, prompts).
- AI guardrails: see config/decision_tables/ai_guardrails.json (allow/deny/throttle/approval).
- Budget and quality defaults: kpi_config defaults.aiBudget and defaults.dataQuality.

## Flow
1) Load datasets defined in config/datasets.
2) Compute KPIs using calculation hints from config/kpis.
3) Run preflight: data age, completeness, budget headroom.
4) Apply decision tables; choose rules-only vs AI vs throttle/deny.
5) If AI allowed, build prompt from promptTemplate and log cost estimate.
6) Store outputs + decisions for audit and future tuning.

## Incremental implementation steps
- Wire a small loader to read kpi_config.json and ai_guardrails.json at startup.
- Replace hard-coded KPI targets with values from config/kpis.
- Add a rule evaluator that matches incoming KPI values against decision table entries.
- Wrap all AI calls behind a function that checks guardrails and logs decisions.
- Add a feedback store (CSV/JSON/db) to capture user corrections and rule misses.

## Notes
- Keep config under version control with semantic versioning in the config file.
- Prefer exceptions-only AI (trigger: exceptions_only) to minimize spend.
- Expose a simple UI toggle to simulate decision outcomes without calling AI.
