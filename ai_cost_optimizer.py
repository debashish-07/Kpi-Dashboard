"""
AI Cost Optimization & Control System
Implements cost-aware, rule-first AI triggering with budget caps, caching, and role-based access.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple, Callable
from enum import Enum
import hashlib


class AIModelTier(Enum):
    """AI model tier strategy."""
    LIGHTWEIGHT = "lightweight"  # Cost-efficient: Ollama, Claude Haiku
    STANDARD = "standard"        # Balanced: Gemini Flash, Claude Sonnet
    ADVANCED = "advanced"        # Capable: Gemini Pro, Claude Opus


class AICostManager:
    """Manages AI usage, budget caps, and cost optimization."""
    
    def __init__(self, budget_config: Optional[Dict[str, Any]] = None, 
                 cost_log_dir: str = 'reports/ai_cost_logs'):
        """
        Initialize AI cost manager.
        
        Args:
            budget_config: Budget configuration (daily limit, per-call limit, etc.)
            cost_log_dir: Directory for cost tracking logs
        """
        self.cost_log_dir = cost_log_dir
        os.makedirs(cost_log_dir, exist_ok=True)
        
        # Default budget config
        default_budget: Dict[str, float | int] = {
            'monthly_limit_usd': 500,
            'daily_limit_usd': 20,
            'per_call_limit_usd': 0.05,
            'alert_threshold_pct': 80
        }
        
        # Handle both camelCase (from config) and snake_case formats
        if budget_config:
            self.budget: Dict[str, float | int] = default_budget.copy()
            # Map camelCase to snake_case
            if 'dailyUsd' in budget_config:
                self.budget['daily_limit_usd'] = budget_config['dailyUsd']
            if 'perCallUsd' in budget_config:
                self.budget['per_call_limit_usd'] = budget_config['perCallUsd']
            if 'monthlyUsd' in budget_config:
                self.budget['monthly_limit_usd'] = budget_config['monthlyUsd']
            # Update with any snake_case keys
            self.budget.update({k: v for k, v in budget_config.items() 
                              if '_' in k and k in default_budget})
        else:
            self.budget: Dict[str, float | int] = default_budget
        
        self.monthly_spent: float = 0.0
        self.daily_spent: float = 0.0
        self.call_count: int = 0
        self.load_monthly_usage()
    
    def load_monthly_usage(self) -> None:
        """Load current month's spending from log."""
        today = datetime.now()
        month_file = os.path.join(
            self.cost_log_dir,
            f"usage_{today.strftime('%Y%m')}.json"
        )
        
        if os.path.exists(month_file):
            with open(month_file, 'r') as f:
                data = json.load(f)
                self.monthly_spent = data.get('monthly_spent', 0)
    
    def can_afford_ai_call(self, estimated_cost: float) -> Tuple[bool, str]:
        """
        Check if AI call is within budget.
        
        Args:
            estimated_cost: Estimated cost in USD
        
        Returns:
            Tuple of (can_afford, reason)
        """
        # Check per-call limit
        if estimated_cost > self.budget['per_call_limit_usd']:
            return False, f"Exceeds per-call limit ${self.budget['per_call_limit_usd']}"
        
        # Check daily limit
        if self.daily_spent + estimated_cost > self.budget['daily_limit_usd']:
            return False, f"Would exceed daily limit ${self.budget['daily_limit_usd']}"
        
        # Check monthly limit
        if self.monthly_spent + estimated_cost > self.budget['monthly_limit_usd']:
            return False, f"Would exceed monthly limit ${self.budget['monthly_limit_usd']}"
        
        return True, "Budget available"
    
    def get_budget_alerts(self) -> List[Dict[str, Any]]:
        """
        Generate budget alerts if thresholds exceeded.
        
        Returns:
            List of alert dictionaries
        """
        alerts: List[Dict[str, Any]] = []
        threshold: float = float(self.budget['alert_threshold_pct']) / 100
        
        # Monthly alert
        monthly_ratio: float = self.monthly_spent / float(self.budget['monthly_limit_usd'])
        if monthly_ratio >= threshold:
            alerts.append({
                'type': 'MONTHLY_BUDGET',
                'severity': 'HIGH' if monthly_ratio >= 0.95 else 'WARN',
                'message': f"Monthly AI spending at {monthly_ratio*100:.1f}% of limit (${self.monthly_spent:.2f}/${self.budget['monthly_limit_usd']})",
                'spent': self.monthly_spent,
                'limit': self.budget['monthly_limit_usd']
            })
        
        # Daily alert
        daily_ratio: float = self.daily_spent / float(self.budget['daily_limit_usd'])
        if daily_ratio >= threshold:
            alerts.append({
                'type': 'DAILY_BUDGET',
                'severity': 'HIGH' if daily_ratio >= 0.95 else 'WARN',
                'message': f"Daily AI spending at {daily_ratio*100:.1f}% of limit (${self.daily_spent:.2f}/${self.budget['daily_limit_usd']})",
                'spent': self.daily_spent,
                'limit': self.budget['daily_limit_usd']
            })
        
        return alerts
    
    def log_ai_call(self, call_type: str, model: str, estimated_cost: float, 
                   tokens_used: int = 0, success: bool = True) -> Dict[str, Any]:
        """
        Log an AI API call for cost tracking.
        
        Args:
            call_type: Type of call (summary, analysis, insight)
            model: Model used
            estimated_cost: Cost in USD
            tokens_used: Number of tokens consumed
            success: Whether call succeeded
        
        Returns:
            Call log entry
        """
        log_entry: Dict[str, Any] = {
            'timestamp': datetime.now().isoformat(),
            'call_type': call_type,
            'model': model,
            'estimated_cost': estimated_cost,
            'tokens_used': tokens_used,
            'success': success
        }
        
        if success:
            self.monthly_spent += estimated_cost
            self.daily_spent += estimated_cost
            self.call_count += 1
        
        # Save to daily log
        today = datetime.now()
        daily_file = os.path.join(
            self.cost_log_dir,
            f"daily_{today.strftime('%Y%m%d')}.jsonl"
        )
        
        with open(daily_file, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
        
        return log_entry
    
    def reset_daily_budget(self) -> None:
        """Reset daily spending counter."""
        self.daily_spent = 0
    
    def get_cost_report(self, period: str = 'month') -> Dict[str, Any]:
        """
        Generate cost usage report.
        
        Args:
            period: 'day', 'week', 'month'
        
        Returns:
            Cost report dictionary
        """
        spent: float = self.monthly_spent if period == 'month' else self.daily_spent
        limit: float = float(self.budget['monthly_limit_usd']) if period == 'month' else float(self.budget['daily_limit_usd'])
        
        return {
            'period': period,
            'spent': round(spent, 2),
            'limit': limit,
            'remaining': round(limit - spent, 2),
            'utilization_pct': round((spent / limit) * 100, 1),
            'call_count': self.call_count,
            'alerts': self.get_budget_alerts()
        }


class AIThresholdTrigger:
    """Determines when AI should be invoked based on KPI thresholds."""
    
    def __init__(self, kpi_config: Dict[str, Any]):
        """
        Initialize threshold trigger.
        
        Args:
            kpi_config: KPI configuration with thresholds
        """
        self.kpi_config = kpi_config
        self.validation_rules = kpi_config.get('validation', {})
    
    def should_invoke_ai(self, kpi_id: str, value: float, 
                        target: Dict[str, Any]) -> Tuple[bool, str]:
        """
        Determine if AI should be invoked for this KPI.
        
        Args:
            kpi_id: KPI identifier
            value: Current KPI value
            target: Target definition
        
        Returns:
            Tuple of (should_invoke, reason)
        """
        operator = target.get('operator', '>=')
        target_val = target.get('value', 0)
        threshold = self.validation_rules.get('deviationThreshold', 10)
        
        # Check if target is met
        if self._check_operator(value, operator, target_val):
            return False, "Target met - no AI needed"
        
        # Check deviation magnitude
        deviation = abs(value - target_val) / target_val * 100 if target_val != 0 else 0
        
        if deviation > threshold:
            return True, f"Deviation {deviation:.1f}% exceeds threshold {threshold}%"
        
        return False, f"Deviation {deviation:.1f}% within acceptable range"
    
    def select_model_tier(self, complexity: str = 'routine', 
                         budget_tight: bool = False) -> AIModelTier:
        """
        Select appropriate model tier based on complexity and budget.
        
        Args:
            complexity: 'routine', 'moderate', 'complex'
            budget_tight: Whether budget is constrained
        
        Returns:
            Recommended model tier
        """
        if budget_tight or complexity == 'routine':
            return AIModelTier.LIGHTWEIGHT
        elif complexity == 'moderate':
            return AIModelTier.STANDARD
        else:
            return AIModelTier.ADVANCED
    
    def _check_operator(self, actual: float, operator: str, target: float) -> bool:
        """Helper to check operator condition."""
        operators: Dict[str, Callable[[float, float], bool]] = {
            '>=': lambda a, t: a >= t,
            '<=': lambda a, t: a <= t,
            '>': lambda a, t: a > t,
            '<': lambda a, t: a < t,
            '==': lambda a, t: a == t,
        }
        return operators.get(operator, lambda a, t: True)(actual, target)


class AIInsightCache:
    """Cache for AI-generated insights to avoid redundant calls."""
    
    def __init__(self, cache_dir: str = 'reports/ai_cache'):
        """
        Initialize insight cache.
        
        Args:
            cache_dir: Directory for cache storage
        """
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.cache_ttl_days = 30
    
    def get_cache_key(self, kpi_id: str, pattern: str, period: str) -> str:
        """
        Generate cache key for insight.
        
        Args:
            kpi_id: KPI identifier
            pattern: Pattern description (e.g., "high_deviation")
            period: Reporting period
        
        Returns:
            Cache key hash
        """
        key_str = f"{kpi_id}_{pattern}_{period}"
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get_cached_insight(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached insight if available and fresh.
        
        Args:
            cache_key: Cache key hash
        
        Returns:
            Cached insight or None if expired/missing
        """
        cache_file = os.path.join(self.cache_dir, f'{cache_key}.json')
        
        if not os.path.exists(cache_file):
            return None
        
        with open(cache_file, 'r') as f:
            cached = json.load(f)
        
        # Check TTL
        created = datetime.fromisoformat(cached['created_at'])
        age_days = (datetime.now() - created).days
        
        if age_days > self.cache_ttl_days:
            os.remove(cache_file)
            return None
        
        cached['retrieved_from_cache'] = True
        return cached
    
    def cache_insight(self, cache_key: str, insight: str, 
                     metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Cache an AI-generated insight.
        
        Args:
            cache_key: Cache key hash
            insight: AI-generated insight text
            metadata: Additional metadata
        
        Returns:
            Path to cached file
        """
        cache_entry: Dict[str, Any] = {
            'cache_key': cache_key,
            'insight': insight,
            'created_at': datetime.now().isoformat(),
            'metadata': metadata or {},
            'hits': 0
        }
        
        cache_file = os.path.join(self.cache_dir, f'{cache_key}.json')
        
        with open(cache_file, 'w') as f:
            json.dump(cache_entry, f, indent=2)
        
        return cache_file
    
    def record_cache_hit(self, cache_key: str) -> None:
        """Record a cache hit."""
        cache_file = os.path.join(self.cache_dir, f'{cache_key}.json')
        
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                entry = json.load(f)
            
            entry['hits'] = entry.get('hits', 0) + 1
            entry['last_hit'] = datetime.now().isoformat()
            
            with open(cache_file, 'w') as f:
                json.dump(entry, f, indent=2)


class SensitiveDataFilter:
    """Filters and masks sensitive data before sending to AI."""
    
    def __init__(self, filter_config: Optional[Dict[str, Any]] = None):
        """
        Initialize data filter.
        
        Args:
            filter_config: Configuration for sensitive fields
        """
        self.filter_config = filter_config or {
            'sensitive_fields': [
                'customer_id', 'customer_name', 'pricing',
                'cost', 'price', 'revenue', 'margin',
                'account_number', 'ssn', 'email'
            ],
            'mask_pattern': '***REDACTED***',
            'block_fields': [
                'internal_formula', 'business_logic',
                'password', 'api_key', 'token'
            ]
        }
    
    def filter_for_ai(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Filter data for safe AI consumption.
        
        Args:
            data: Raw data dictionary
        
        Returns:
            Filtered data safe for AI
        """
        filtered: Dict[str, Any] = {}
        
        for key, value in data.items():
            # Block entirely if in block list
            if key.lower() in self.filter_config['block_fields']:
                continue
            
            # Mask if sensitive
            if key.lower() in self.filter_config['sensitive_fields']:
                filtered[key] = self.filter_config['mask_pattern']
            else:
                filtered[key] = value
        
        return filtered
    
    def create_ai_summary(self, kpis: Dict[str, float], 
                         metadata: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Create safe, AI-appropriate summary from aggregated KPIs.
        Only derived data, no raw ERP records.
        
        Args:
            kpis: Aggregated KPI values (already safe)
            metadata: Period and context metadata
        
        Returns:
            Safe summary for AI
        """
        return {
            'period': metadata.get('period') if metadata else None,
            'kpi_summary': kpis,
            'summary_only': True,
            'raw_data_included': False
        }


class RoleBasedAIAccess:
    """Role-based access control for AI features."""
    
    def __init__(self, roles_config: Optional[Dict[str, Any]] = None):
        """
        Initialize RBAC.
        
        Args:
            roles_config: Role definitions with AI permissions
        """
        self.roles = roles_config or {
            'admin': {'ai_access': True, 'budget_override': True},
            'analyst': {'ai_access': True, 'budget_override': False},
            'viewer': {'ai_access': False, 'budget_override': False},
            'bot': {'ai_access': True, 'budget_override': True}
        }
    
    def can_access_ai(self, user_role: str) -> Tuple[bool, str]:
        """
        Check if user role can access AI features.
        
        Args:
            user_role: User's assigned role
        
        Returns:
            Tuple of (allowed, reason)
        """
        role_config = self.roles.get(user_role.lower())
        
        if not role_config:
            return False, f"Unknown role: {user_role}"
        
        if role_config.get('ai_access'):
            return True, f"Role {user_role} has AI access"
        
        return False, f"Role {user_role} does not have AI access"
    
    def can_override_budget(self, user_role: str) -> bool:
        """
        Check if user can override budget limits.
        
        Args:
            user_role: User's assigned role
        
        Returns:
            True if budget override allowed
        """
        role_config = self.roles.get(user_role.lower(), {})
        return role_config.get('budget_override', False)


def create_ai_decision_summary(cost_report: Dict[str, Any],
                              should_invoke: bool,
                              threshold_reason: str,
                              role_allowed: bool) -> Dict[str, Any]:
    """
    Create comprehensive AI decision summary.
    
    Returns:
        Decision summary with all factors
    """
    return {
        'timestamp': datetime.now().isoformat(),
        'ai_recommended': should_invoke,
        'reason': threshold_reason,
        'budget_available': cost_report['remaining'] > 0,
        'budget_utilization_pct': cost_report['utilization_pct'],
        'role_authorized': role_allowed,
        'final_decision': should_invoke and role_allowed and cost_report['remaining'] > 0,
        'fallback_to_rules': not should_invoke or not role_allowed or cost_report['remaining'] <= 0,
        'cost_report': cost_report
    }
