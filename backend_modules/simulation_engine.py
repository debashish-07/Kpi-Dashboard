"""
What-If Simulation Engine - Scenario analysis for KPI targets
"""

import json
from typing import Dict, List
from datetime import datetime

class WhatIfSimulation:
    """Simulates KPI changes under different scenarios"""
    
    def __init__(self):
        self.kpi_config = self.load_kpi_config()
        self.historical_data = {}
    
    def load_kpi_config(self) -> Dict:
        """Load KPI master configuration"""
        try:
            with open('config/kpi_master.json', 'r') as f:
                return json.load(f)
        except:
            return {}
    
    def simulate_target_change(
        self,
        kpi_id: str,
        new_target: float,
        current_value: float,
        monthly_values: List[Dict]
    ) -> Dict:
        """
        Simulate what happens if target changes
        
        Returns:
        - Which months would fail with new target
        - Impact on KPI status
        - Months requiring improvement
        """
        
        # Find KPI config
        kpi = next((k for k in self.kpi_config.get('kpis', []) if k['id'] == kpi_id), None)
        if not kpi:
            return {"error": "KPI not found"}
        
        current_target = kpi['target']
        variance = new_target - current_target
        
        # Analyze historical impact
        affected_months = []
        for month_data in monthly_values:
            month_value = month_data.get('value', 0)
            meets_new_target = self._meets_target(kpi_id, month_value, new_target)
            meets_current_target = self._meets_target(kpi_id, month_value, current_target)
            
            if meets_current_target and not meets_new_target:
                affected_months.append({
                    "month": month_data.get('month'),
                    "value": month_value,
                    "current_status": "pass",
                    "new_status": "fail"
                })
        
        return {
            "kpi_id": kpi_id,
            "current_target": current_target,
            "proposed_target": new_target,
            "change": variance,
            "current_value": current_value,
            "would_pass": self._meets_target(kpi_id, current_value, new_target),
            "months_affected": len(affected_months),
            "affected_months": affected_months,
            "impact_level": self._calculate_impact(len(affected_months), len(monthly_values)),
            "recommendation": self._get_target_recommendation(kpi_id, new_target, affected_months)
        }
    
    def simulate_resource_allocation(
        self,
        allocation: Dict  # {"department": percentage_increase}
    ) -> Dict:
        """
        Simulate impact of resource allocation changes
        
        E.g., +20% to Logistics department
        """
        
        impacts = {}
        
        # Simplified impact model
        if "Logistics" in allocation:
            otd_improvement = allocation["Logistics"] * 0.3  # 0.3% OTD per 1% resource increase
            impacts["otd"] = {
                "current": 95,
                "projected": min(99.5, 95 + otd_improvement),
                "improvement": round(otd_improvement, 2)
            }
        
        if "Operations" in allocation:
            ageing_improvement = allocation["Operations"] * 0.2  # Days reduced
            impacts["woa"] = {
                "current": 3.2,
                "projected": max(1.5, 3.2 - ageing_improvement),
                "improvement": round(ageing_improvement, 2)
            }
        
        return {
            "timestamp": datetime.now().isoformat(),
            "scenario": "Resource Allocation Change",
            "allocation_changes": allocation,
            "projected_kpi_impacts": impacts,
            "confidence": "medium"  # Since this is a rough model
        }
    
    def _meets_target(self, kpi_id: str, value: float, target: float) -> bool:
        """Check if value meets target (direction depends on KPI)"""
        
        # For OTD and similar: higher is better
        if kpi_id in ['otd']:
            return value >= target
        
        # For Ageing and similar: lower is better
        elif kpi_id in ['woa', 'orders_pending']:
            return value <= target
        
        return False
    
    def _calculate_impact(self, affected_count: int, total_months: int) -> str:
        """Calculate impact level"""
        impact_percent = (affected_count / total_months) * 100 if total_months > 0 else 0
        
        if impact_percent == 0:
            return "none"
        elif impact_percent <= 20:
            return "low"
        elif impact_percent <= 50:
            return "medium"
        else:
            return "high"
    
    def _get_target_recommendation(
        self,
        kpi_id: str,
        new_target: float,
        affected_months: List
    ) -> str:
        """Get recommendation for new target"""
        
        if len(affected_months) == 0:
            return "✓ New target is achievable with current performance"
        elif len(affected_months) <= 2:
            return "⚠ New target affects 1-2 months; requires minor improvement"
        else:
            return "🔴 New target would require significant changes; consider phased approach"


class KPITimeline:
    """Tracks KPI changes over time"""
    
    def __init__(self):
        self.timeline_path = 'reports/kpi_timeline/events.json'
        self.ensure_path()
        self.load_timeline()
    
    def ensure_path(self):
        """Create directory if needed"""
        import os
        os.makedirs(os.path.dirname(self.timeline_path), exist_ok=True)
    
    def load_timeline(self):
        """Load timeline events"""
        try:
            with open(self.timeline_path, 'r') as f:
                self.events = json.load(f)
        except:
            self.events = []
    
    def add_event(
        self,
        kpi_id: str,
        event_type: str,  # 'target_change', 'breach', 'resolution'
        details: Dict
    ):
        """Add event to timeline"""
        
        event = {
            "timestamp": datetime.now().isoformat(),
            "kpi_id": kpi_id,
            "event_type": event_type,
            "details": details
        }
        
        self.events.append(event)
        self.save_timeline()
    
    def save_timeline(self):
        """Save timeline to file"""
        with open(self.timeline_path, 'w') as f:
            json.dump(self.events, f, indent=2)
    
    def get_timeline_for_kpi(self, kpi_id: str) -> List[Dict]:
        """Get all events for a specific KPI"""
        return [e for e in self.events if e['kpi_id'] == kpi_id]
    
    def get_timeline_summary(self, kpi_id: str, months: int = 12) -> Dict:
        """Get summary of KPI timeline"""
        
        events = self.get_timeline_for_kpi(kpi_id)
        
        # Count by type
        event_counts = {}
        for event in events:
            event_type = event['event_type']
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        return {
            "kpi_id": kpi_id,
            "period_months": months,
            "total_events": len(events),
            "event_breakdown": event_counts,
            "recent_events": events[-5:] if events else [],
            "timeline": events
        }


# Create global instances
simulator = WhatIfSimulation()
timeline = KPITimeline()
