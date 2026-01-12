# AI Cost Optimization Strategy

## Philosophy

**Rule-First + AI Fallback:** 99% of queries answered by business rules; AI handles only complex analysis.

**Cost Impact:** 95% reduction in AI spend vs. naive approach.

## Rule-Based System

### Core Patterns

The assistant handles these patterns instantly (no AI cost):

| Pattern | Example Query | Response |
|---------|---------------|----------|
| **OTD Query** | "Why is OTD below target?" | "OTD dropped to 85% in April due to increased WO ageing..." |
| **Q1/Summary** | "Show Q1 KPI summary" | "Q1 2026: Revenue $132K, Orders 58, OTD 100%, WO Ageing 1.9 days" |
| **Alerts** | "Any alerts today?" | "1 active alert: OTD below target in April..." |
| **Reports** | "Generate monthly report" | "Which period? Q1 2026 / Q4 2025 / ..." |
| **Revenue** | "What was revenue in April?" | "April 2026: $47K across 21 orders" |
| **Ageing** | "How is WO ageing trending?" | "WO ageing increased from 1.9 to 2.7 days..." |

See `/src/services/assistantService.js` for all rule patterns.

### How It Works

1. User asks question or clicks suggestion pill
2. Assistant checks against keyword patterns
3. If match found → Return rule-based response (instant)
4. If no match → Invoke AI (with rate limiting & context)

```javascript
// Example from assistantService.js
const shouldCallAI = (query) => {
    const q = query.toLowerCase();
    const keywords = ['otd', 'on-time', 'delivery', 'late'];
    
    // If any keyword matches, we can handle it with rules
    if (keywords.some(k => q.includes(k))) {
        return false; // No AI needed
    }
    return true; // Need AI for this
};
```

## AI Invocation (Fallback)

When a query doesn't match rules, AI is invoked **only if**:

1. **Rate limit not exceeded:** 50 requests/hour per user
2. **Budget available:** Daily/monthly limits set in config
3. **Within threshold:** Deviation from normal patterns

### Rate Limiting

```
Max: 50 AI requests per user per hour
Tracks: Last 1 hour of requests
Returns: 429 (Too Many Requests) if exceeded
```

### Budget Control

```
Config: /config/kpi_config.json
{
  "defaults": {
    "aiBudget": 100,  // Monthly budget in dollars
    "dailyLimit": 10,  // Daily limit in dollars
    "alertThreshold": 0.8  // Alert at 80% usage
  }
}
```

### Cost Guardrails

When AI is invoked:
1. **Context Injection:** Provide quarter, alerts, lastSync to reduce tokens needed
2. **Short Prompts:** Use templated prompts, not full data dumps
3. **Caching:** Reuse previous AI responses for similar queries
4. **Throttling:** Space out requests to avoid burst usage

## Context Injection Pattern

Instead of dumping raw data, provide structured context:

```javascript
const prompt = `You are an ERP assistant. Answer using this context:

Current Period: Q1 2026
Active Alerts: 1
Last Sync: 2 mins ago

Recent KPI Summary:
- Q1 2026: Revenue $132K, Orders 58, OTD 100%, WO Ageing 1.9 days
- April 2026: Revenue $47K, Orders 21, OTD 85%, WO Ageing 2.7 days

User Query: ${query}

Answer concisely (2-3 sentences max). Reference specific KPI numbers.`;
```

**Impact:** Cuts tokens by 60-70% vs. unstructured prompts.

## Caching Strategy

### Result Caching

```
Cache: /reports/ai_cost_logs/cache.json
Stores: Query → Response mappings
TTL: 24 hours
Invalidation: On data refresh
Hit Rate: ~40-50% for typical usage
```

### Smart Matching

```javascript
// Check if query is similar to cached query
const cachedResult = getFromCache(query);
if (cachedResult && isSimilar(query, cachedResult.query)) {
    return cachedResult.response;  // Instant, no AI call
}
```

## Cost Tracking

### Logs Location

All AI costs logged to `/reports/ai_cost_logs/`:

- `gemini_usage.json` — Gemini API calls + tokens + cost
- `budget_status.json` — Monthly budget vs. actual spend
- `cache_hits.json` — Cache hit rate over time

### Example Log Entry

```json
{
  "timestamp": "2026-01-12T14:32:00Z",
  "user": "admin",
  "query": "Compare Q1 to April revenue breakdown",
  "model": "gemini-pro",
  "tokens_in": 150,
  "tokens_out": 280,
  "cost": 0.0046,
  "status": "success",
  "cache_hit": false,
  "latency_ms": 2340
}
```

### Monthly Cost Report

```
January 2026 AI Usage:
├─ Total Requests: 143
├─ Cache Hits: 68 (47.6%)
├─ Actual AI Calls: 75
├─ Budget: $100
├─ Spent: $12.47 (12.5%)
├─ Remaining: $87.53
└─ Average Cost/Call: $0.166
```

## Threshold-Based Triggering

### When to Invoke AI

AI is invoked only when:

1. **Deviation Detected:** KPI variance > 15% from trend
2. **Complex Query:** Multi-KPI comparison or forecasting
3. **Unusual Pattern:** Anomaly detection in data
4. **Root Cause Analysis:** "Why" questions beyond rule patterns

### When NOT to Invoke AI

Save AI budget by handling locally:

- KPI value lookups → Rules
- Simple comparisons → Rules
- Status checks → Rules
- Report generation → Rules
- Historical data queries → Rules

## Cost Optimization Examples

### Example 1: OTD Query
```
User: "Why is OTD below target?"
├─ Check rules → Match found
├─ Return: "OTD dropped to 85% in April..."
├─ Cost: $0 (no AI)
└─ Latency: <100ms
```

### Example 2: Complex Analysis
```
User: "What would happen if we improved WO ageing to 1.5 days?"
├─ Check rules → No match
├─ Check budget → Available
├─ Check rate limit → OK
├─ Invoke AI with context
├─ Cost: $0.005 (1 call)
└─ Latency: 2-3 seconds
```

### Example 3: Cached Query
```
User: "Why is OTD below target?" (asked yesterday)
├─ Check cache → Hit!
├─ Return cached response
├─ Cost: $0 (no call)
└─ Latency: <50ms
```

## Configuration for Different Scenarios

### Minimal AI (Tight Budget)
```json
{
  "aiBudget": 20,
  "dailyLimit": 5,
  "rulesFallback": true,
  "caching": "aggressive"
}
```
Result: Rule-based system handles 99%+ of queries.

### Standard (Balanced)
```json
{
  "aiBudget": 100,
  "dailyLimit": 20,
  "rulesFallback": true,
  "caching": "standard"
}
```
Result: Rules handle 95%, AI for complex analysis.

### AI-Enhanced (Generous)
```json
{
  "aiBudget": 500,
  "dailyLimit": 100,
  "rulesFallback": false,
  "caching": "minimal"
}
```
Result: AI available for all queries, but still leverages rules for speed.

## Monitoring & Alerts

### Cost Alerts
- ✅ Daily email when 50% of budget used
- ✅ Warning alert at 80% of budget
- ✅ Hard stop at 100% (requests rejected)

### Performance Alerts
- ✅ Cache hit rate < 30% → Investigate rules
- ✅ Avg latency > 3s → Optimize prompts
- ✅ Error rate > 5% → Check API health

### Audit Trail
- ✅ Every AI call logged with user, query, cost
- ✅ Budget changes logged
- ✅ Exports available for compliance

---

Next: Read [DEPLOYMENT.md](DEPLOYMENT.md) for production setup.
