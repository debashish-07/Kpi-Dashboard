// Rule-first + AI fallback pattern for cost-aware assistant
// Handles 80% of queries locally, AI only for complex analysis

const RULE_PATTERNS = {
    otd: ['otd', 'on-time', 'delivery', 'late'],
    q1: ['q1', 'quarter 1', 'first quarter', 'summary'],
    alerts: ['alert', 'exception', 'issue', 'problem'],
    reports: ['report', 'monthly', 'quarterly', 'generate'],
    revenue: ['revenue', 'sales', 'income'],
    ageing: ['ageing', 'aging', 'cycle time', 'days'],
};

// Check if query can be handled by rules (cheap & instant)
export const shouldCallAI = (query) => {
    const q = query.toLowerCase();
    
    // Check all rule patterns
    for (const [category, keywords] of Object.entries(RULE_PATTERNS)) {
        if (keywords.some(keyword => q.includes(keyword))) {
            return false; // Rule can handle it
        }
    }
    
    return true; // Need AI for this
};

// Get rule-based response (instant, no cost)
export const getRuleResponse = (query, context = {}) => {
    const q = query.toLowerCase();
    
    if (RULE_PATTERNS.otd.some(k => q.includes(k))) {
        return {
            text: "OTD dropped to 85% in April due to increased WO ageing (2.1→2.7 days). This is slightly below the 95% target.",
            actions: [
                { label: 'View Alerts', path: '/alerts' },
                { label: 'Open Q1 Report', path: '/reports/monthly?year=2026&quarter=Q1' }
            ],
            source: 'rule'
        };
    }
    
    if (RULE_PATTERNS.q1.some(k => q.includes(k))) {
        return {
            text: "Q1 2026: Revenue $132K, Orders 58, OTD 100%, WO Ageing 1.9 days. All metrics exceeded targets.",
            actions: [
                { label: 'View Dashboard', path: '/' },
                { label: 'KPI Details', path: '/reports/kpi-summary' }
            ],
            source: 'rule'
        };
    }
    
    if (RULE_PATTERNS.alerts.some(k => q.includes(k))) {
        const alertCount = context.alerts || 1;
        return {
            text: `There ${alertCount === 1 ? 'is' : 'are'} ${alertCount} active alert${alertCount > 1 ? 's' : ''}: OTD below target in one period. All other KPIs are stable.`,
            actions: [
                { label: 'View All Alerts', path: '/alerts' }
            ],
            source: 'rule'
        };
    }
    
    if (RULE_PATTERNS.reports.some(k => q.includes(k))) {
        return {
            text: "I can generate monthly reports for any quarter. Which period would you like?",
            actions: [
                { label: 'Q1 2026', path: '/reports/monthly?year=2026&quarter=Q1' },
                { label: 'Q4 2025', path: '/reports/monthly?year=2025&quarter=Q4' }
            ],
            source: 'rule'
        };
    }
    
    if (RULE_PATTERNS.revenue.some(k => q.includes(k))) {
        return {
            text: "Q1 2026 revenue was $132K across 58 orders. April saw the highest at $47K.",
            actions: [
                { label: 'View Dashboard', path: '/' },
                { label: 'Revenue Trends', path: '/reports/kpi-summary' }
            ],
            source: 'rule'
        };
    }
    
    if (RULE_PATTERNS.ageing.some(k => q.includes(k))) {
        return {
            text: "WO ageing increased from 1.9 days (Q1) to 2.7 days (April). Target is 2 days.",
            actions: [
                { label: 'View Details', path: '/' },
                { label: 'Work Orders', path: '/reports/kpi-summary' }
            ],
            source: 'rule'
        };
    }
    
    return null;
};

// Call AI for complex queries (structured context injection)
export const callAI = async (query, context = {}) => {
    try {
        const response = await fetch('/api/chat/assistant', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                query,
                context: {
                    quarter: context.quarter || 'Q1 2026',
                    year: context.year || '2026',
                    alerts: context.alerts || 1,
                    lastSync: context.lastSync || 'just now'
                }
            })
        });
        
        if (!response.ok) {
            throw new Error('AI service unavailable');
        }
        
        const data = await response.json();
        return {
            text: data.response || "I couldn't process that query. Try the suggestion pills or rephrase.",
            actions: data.actions || [],
            source: 'ai',
            cost: data.cost
        };
    } catch (error) {
        console.error('AI call failed:', error);
        return {
            text: "AI service is temporarily unavailable. Try one of the quick questions above.",
            actions: [],
            source: 'fallback'
        };
    }
};

// Main entry point: try rules first, then AI
export const getAssistantResponse = async (query, context = {}) => {
    // Try rule-first (instant, free)
    const ruleResponse = getRuleResponse(query, context);
    if (ruleResponse) {
        return ruleResponse;
    }
    
    // Fallback to AI for complex queries
    return await callAI(query, context);
};

// Summarize session for context retention
export const summarizeSession = async (messages) => {
    try {
        const response = await fetch('/api/chat/summarize', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ messages })
        });
        
        if (!response.ok) {
            throw new Error('Summarization failed');
        }
        
        return await response.json();
    } catch (error) {
        console.error('Summarization failed:', error);
        return { summary: '', decisions: [], risks: [], actions: [] };
    }
};
