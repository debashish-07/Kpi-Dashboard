"""
Data Validation Module - Ensures data integrity
"""

class DataValidator:
    @staticmethod
    def validate_kpi_value(value, kpi_type, target):
        """Validate KPI value against expected range"""
        if value is None:
            return False, "Value cannot be None"
        
        if kpi_type in ['OTD', 'Plan_vs_Actual', 'Attrition']:
            if not (0 <= value <= 100):
                return False, "Percentage must be 0-100"
        elif kpi_type == 'WO_Ageing':
            if value < 0:
                return False, "Days cannot be negative"
        
        return True, "Valid"
    
    @staticmethod
    def validate_monthly_data(data):
        """Validate 12-month data structure"""
        required_months = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar']
        if len(data) != 12:
            return False, f"Expected 12 months, got {len(data)}"
        return True, "Valid monthly data"
