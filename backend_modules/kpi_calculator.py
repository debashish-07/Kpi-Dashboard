"""
KPI Calculator Module - Handles all KPI calculations
Source: KPI Master Table
"""

class KPICalculator:
    def __init__(self):
        self.kpi_master = {
            'Revenue': {'target': 1700, 'uom': '$K', 'formula': 'sum_deliveries'},
            'Orders': {'target': 600, 'uom': 'Count', 'formula': 'count_orders'},
            'OTD': {'target': 95, 'uom': '%', 'formula': 'otd_percentage'},
            'WO_Ageing': {'target': 2.5, 'uom': 'Days', 'formula': 'avg_ageing'},
            'Attrition': {'target': 2.0, 'uom': '%', 'formula': 'attrition_rate'},
            'Plan_vs_Actual': {'target': 95, 'uom': '%', 'formula': 'variance_percentage'}
        }
    
    def calculate_kpi(self, kpi_name, data):
        """Calculate KPI based on formula"""
        if kpi_name not in self.kpi_master:
            return None
        
        kpi = self.kpi_master[kpi_name]
        # Implementation would call formula based on kpi['formula']
        return {'value': None, 'target': kpi['target'], 'status': 'pending'}
    
    def evaluate_status(self, value, target, kpi_type):
        """Determine status: Excellent/Normal/Warning/Critical"""
        if value is None:
            return 'Unknown'
        
        if kpi_type in ['OTD', 'Plan_vs_Actual']:
            if value >= target: return 'Excellent'
            if value >= target - 5: return 'Normal'
            if value >= target - 10: return 'Warning'
            return 'Critical'
        elif kpi_type == 'WO_Ageing':
            if value <= target: return 'Excellent'
            if value <= target + 0.5: return 'Normal'
            if value <= target + 1: return 'Warning'
            return 'Critical'
        return 'Normal'

# Initialize globally
kpi_calc = KPICalculator()
