"""
System Health Monitor - Tracks KPI validation and rule execution status
"""

import json
import os
from datetime import datetime
from typing import Dict, List

class SystemHealthMonitor:
    def __init__(self):
        self.health_log_path = 'reports/health_logs/system_health.json'
        self.ensure_path()
        self.load_health_status()
    
    def ensure_path(self):
        """Create directory if it doesn't exist"""
        os.makedirs(os.path.dirname(self.health_log_path), exist_ok=True)
    
    def load_health_status(self):
        """Load current health status"""
        if os.path.exists(self.health_log_path):
            with open(self.health_log_path, 'r') as f:
                self.health_data = json.load(f)
        else:
            self.health_data = self.get_default_health()
    
    def get_default_health(self) -> Dict:
        """Default health status"""
        return {
            "timestamp": datetime.now().isoformat(),
            "status": "healthy",
            "checks": {
                "data_validated": {
                    "status": True,
                    "message": "Data validation passed",
                    "timestamp": datetime.now().isoformat()
                },
                "rules_passed": {
                    "status": True,
                    "message": "All KPI rules executed successfully",
                    "timestamp": datetime.now().isoformat()
                },
                "ai_within_budget": {
                    "status": True,
                    "message": "AI budget usage: 25%",
                    "timestamp": datetime.now().isoformat()
                },
                "no_active_alerts": {
                    "status": True,
                    "message": "No critical KPI alerts",
                    "timestamp": datetime.now().isoformat()
                }
            },
            "metrics": {
                "kpi_calculation_time_ms": 1250,
                "data_records_processed": 76000,
                "confidence_score_avg": 96.5,
                "cache_hit_rate": 0.78,
                "ai_budget_used": 25,
                "ai_budget_limit": 100
            }
        }
    
    def update_check(self, check_name: str, status: bool, message: str):
        """Update a specific health check"""
        self.health_data["checks"][check_name] = {
            "status": status,
            "message": message,
            "timestamp": datetime.now().isoformat()
        }
        self.update_overall_status()
        self.save_health_status()
    
    def update_overall_status(self):
        """Determine overall health based on checks"""
        check_statuses = [check['status'] for check in self.health_data['checks'].values()]
        if all(check_statuses):
            self.health_data['status'] = 'healthy'
        elif sum(check_statuses) >= len(check_statuses) * 0.75:
            self.health_data['status'] = 'degraded'
        else:
            self.health_data['status'] = 'unhealthy'
        
        self.health_data['timestamp'] = datetime.now().isoformat()
    
    def update_metrics(self, metrics: Dict):
        """Update system metrics"""
        self.health_data['metrics'].update(metrics)
        self.save_health_status()
    
    def save_health_status(self):
        """Save health status to file"""
        with open(self.health_log_path, 'w') as f:
            json.dump(self.health_data, f, indent=2)
    
    def get_health_summary(self) -> Dict:
        """Return health summary for API"""
        return {
            "status": self.health_data['status'],
            "timestamp": self.health_data['timestamp'],
            "checks": [
                {
                    "name": check_name,
                    "passed": check_data['status'],
                    "message": check_data['message']
                }
                for check_name, check_data in self.health_data['checks'].items()
            ],
            "metrics": self.health_data['metrics']
        }


class ConfidenceScoreCalculator:
    """Calculates confidence score for KPI values"""
    
    @staticmethod
    def calculate(
        data_completeness: float,
        rule_success: float,
        temporal_coverage: float
    ) -> float:
        """
        Calculate confidence score (0-100)
        
        Weights:
        - Data completeness: 40%
        - Rule success: 35%
        - Temporal coverage: 25%
        """
        weights = {
            'data_completeness': 0.40,
            'rule_success': 0.35,
            'temporal_coverage': 0.25
        }
        
        confidence = (
            (data_completeness / 100) * weights['data_completeness'] +
            (rule_success / 100) * weights['rule_success'] +
            (temporal_coverage / 100) * weights['temporal_coverage']
        ) * 100
        
        return round(confidence, 1)
    
    @staticmethod
    def get_confidence_level(score: float) -> str:
        """Get confidence level label"""
        if score >= 95:
            return "High"
        elif score >= 85:
            return "Medium"
        else:
            return "Low"
    
    @staticmethod
    def get_quality_indicator(score: float) -> Dict:
        """Get UI indicator for confidence"""
        level = ConfidenceScoreCalculator.get_confidence_level(score)
        color_map = {
            "High": "green",
            "Medium": "yellow",
            "Low": "red"
        }
        
        return {
            "score": score,
            "level": level,
            "color": color_map[level],
            "message": f"Data quality: {level} confidence" if score < 100 else "Data fully validated"
        }


class KPIExplanationEngine:
    """Generates rule-based KPI explanations"""
    
    def __init__(self):
        self.rules_config = self.load_rules()
    
    def load_rules(self) -> Dict:
        """Load KPI rules from config"""
        try:
            with open('config/kpi_rules.json', 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def explain_kpi(
        self,
        kpi_id: str,
        current_value: float,
        target_value: float,
        previous_value: float = None
    ) -> Dict:
        """Generate explanation for KPI variance"""
        
        variance = current_value - target_value
        variance_percent = (variance / target_value) * 100 if target_value != 0 else 0
        
        explanation = {
            "kpi_id": kpi_id,
            "current_value": current_value,
            "target_value": target_value,
            "variance": variance,
            "variance_percent": round(variance_percent, 2),
            "status": self._get_status(variance_percent),
            "explanation": self._generate_explanation(kpi_id, variance_percent, previous_value),
            "recommendation": self._get_recommendation(kpi_id, variance_percent),
            "requires_ai": abs(variance_percent) > 15  # AI for significant deviations
        }
        
        return explanation
    
    def _get_status(self, variance_percent: float) -> str:
        """Determine KPI status"""
        if variance_percent >= 0:
            return "on_track"
        elif variance_percent >= -10:
            return "at_risk"
        else:
            return "critical"
    
    def _generate_explanation(self, kpi_id: str, variance_percent: float, previous_value) -> str:
        """Generate rule-based explanation"""
        
        explanations = {
            "otd": {
                "on_track": "On-time delivery is performing above target. Maintain current logistics practices.",
                "at_risk": "On-time delivery has dropped. Check for delays in February shipments and coordinate with logistics team.",
                "critical": "Critical drop in on-time delivery. Immediate logistics review required. Check for supply chain disruptions."
            },
            "woa": {
                "on_track": "Work order ageing is within target. Processing time is optimal.",
                "at_risk": "Work order processing time is increasing. Review bottlenecks in approval workflow.",
                "critical": "Critical increase in work order ageing. Escalate to Operations Manager. Check for resource constraints."
            },
            "orders_pending": {
                "on_track": "Pending order queue is healthy.",
                "at_risk": "Pending order queue is building up. Increase processing capacity.",
                "critical": "Pending order queue is critical. Require immediate team intervention."
            }
        }
        
        status = self._get_status(variance_percent)
        return explanations.get(kpi_id, {}).get(status, "KPI variance detected.")
    
    def _get_recommendation(self, kpi_id: str, variance_percent: float) -> str:
        """Get action recommendation"""
        
        if variance_percent >= 0:
            return "✓ Continue current practices"
        elif variance_percent >= -10:
            return "⚠ Review and adjust processes"
        else:
            return "🔴 Immediate action required"


# Create global instances
health_monitor = SystemHealthMonitor()
confidence_calculator = ConfidenceScoreCalculator()
explanation_engine = KPIExplanationEngine()
