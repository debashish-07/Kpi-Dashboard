"""
Rule-Based KPI Output Validation System
Validates AI-generated KPI outputs against predefined rules and thresholds.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Tuple, Optional, TypedDict, Callable, cast


class KPIValidator:
    """Validates KPI outputs against configured rules and thresholds."""

    class ValidationCheck(TypedDict):
        rule: str
        passed: bool
        message: str
        severity: str

    class ValidationSummary(TypedDict):
        timestamp: str
        is_ai_generated: bool
        checks: List['KPIValidator.ValidationCheck']
        overall_status: str
        requires_review: bool
        flagged_items: List[str]

    class BaselineComparison(TypedDict):
        kpi_id: str
        baseline: float
        current: float
        pct_change: float
        within_tolerance: bool
    
    def __init__(self, kpi_config_path: str = 'config/kpi_config.json', 
                 logging_dir: str = 'reports/validation_logs'):
        """
        Initialize validator with KPI configuration.
        
        Args:
            kpi_config_path: Path to KPI configuration JSON
            logging_dir: Directory for validation logs
        """
        self.logging_dir = logging_dir
        os.makedirs(logging_dir, exist_ok=True)
        
        with open(kpi_config_path, 'r', encoding='utf-8') as f:
            self.kpi_config = json.load(f)
        
        self.validation_rules: Dict[str, Any] = self.kpi_config.get('validation', {})
        self.results: List[KPIValidator.ValidationSummary] = []
    
    def validate_kpi_output(self, kpi_id: str, value: float, period: str, 
                           target: Dict[str, Any]) -> Tuple[bool, str, str]:
        """
        Validate a single KPI output value against target.
        
        Args:
            kpi_id: KPI identifier
            value: Calculated KPI value
            period: Period (month, quarter, year)
            target: Target definition with operator and value
        
        Returns:
            Tuple of (passed, message, severity)
        """
        operator = target.get('operator', '>=')
        target_val = target.get('value', 0)
        threshold = self.validation_rules.get('deviationThreshold', 10)  # percent
        
        # Apply operator check
        passed = self._check_operator(value, operator, target_val)
        
        if passed:
            message = f"✓ {kpi_id} ({period}): {value:.2f} meets target {operator} {target_val}"
            severity = "PASS"
        else:
            deviation = abs(value - target_val) / target_val * 100 if target_val != 0 else 0
            if deviation > threshold:
                message = f"✗ {kpi_id} ({period}): {value:.2f} deviates {deviation:.1f}% from target {operator} {target_val}"
                severity = "FLAG"
            else:
                message = f"⚠ {kpi_id} ({period}): {value:.2f} slightly below target {operator} {target_val} ({deviation:.1f}%)"
                severity = "WARN"
        
        return passed, message, severity
    
    def validate_no_negative_days(self, kpi_id: str, value: float) -> Tuple[bool, str, str]:
        """Ensure day-based KPIs are non-negative."""
        uom = next((k.get('uom') for k in self.kpi_config.get('kpis', []) if k.get('id') == kpi_id), None)
        
        if uom == 'days' and value < 0:
            return False, f"✗ {kpi_id}: Negative days value {value:.2f} is invalid", "FAIL"
        return True, f"✓ {kpi_id}: Valid day value {value:.2f}", "PASS"
    
    def validate_percentage_range(self, kpi_id: str, value: float) -> Tuple[bool, str, str]:
        """Ensure percentage-based KPIs are between 0-100."""
        uom = next((k.get('uom') for k in self.kpi_config.get('kpis', []) if k.get('id') == kpi_id), None)
        
        if uom == 'pct' and (value < 0 or value > 100):
            return False, f"✗ {kpi_id}: Percentage {value:.2f}% is outside valid range [0-100]", "FAIL"
        return True, f"✓ {kpi_id}: Valid percentage {value:.2f}%", "PASS"
    
    def validate_required_kpis(self, kpi_ids: List[str], provided_ids: List[str]) -> Tuple[bool, str, str]:
        """Ensure all required KPIs are present."""
        missing = set(kpi_ids) - set(provided_ids)
        if missing:
            return False, f"✗ Missing KPIs: {', '.join(missing)}", "FAIL"
        return True, f"✓ All {len(kpi_ids)} required KPIs present", "PASS"
    
    def validate_ai_confidence(self, confidence: Optional[float]) -> Tuple[bool, str, str]:
        """Check AI confidence threshold."""
        min_confidence = self.validation_rules.get('minAIConfidence', 0.7)
        
        if confidence is None:
            return True, "⚠ AI confidence not provided (skipping check)", "WARN"
        
        if confidence < min_confidence:
            return False, f"✗ AI confidence {confidence:.2f} below threshold {min_confidence}", "FLAG"
        
        return True, f"✓ AI confidence {confidence:.2f} meets threshold", "PASS"
    
    def validate_report(self, report_data: Dict[str, Any], is_ai_generated: bool = False) -> ValidationSummary:
        """
        Comprehensive report validation.
        
        Args:
            report_data: Report data dictionary
            is_ai_generated: Whether report was generated by AI
        
        Returns:
            Validation results dictionary
        """
        validation_summary: KPIValidator.ValidationSummary = {
            'timestamp': datetime.now().isoformat(),
            'is_ai_generated': is_ai_generated,
            'checks': [],
            'overall_status': 'PASS',
            'requires_review': False,
            'flagged_items': []
        }
        
        # Get required KPIs from config
        required_kpi_ids = [k['id'] for k in self.kpi_config.get('kpis', [])]
        
        # Check 1: Required KPIs present
        provided_ids = list(report_data.get('kpis', {}).keys())
        passed, msg, severity = self.validate_required_kpis(required_kpi_ids, provided_ids)
        validation_summary['checks'].append({
            'rule': 'required_kpis',
            'passed': passed,
            'message': msg,
            'severity': severity
        })
        if not passed:
            validation_summary['overall_status'] = 'FAIL'
        
        # Check 2-4: Validate each KPI
        for kpi_id, kpi_data in report_data.get('kpis', {}).items():
            if isinstance(kpi_data, dict):
                kpi_dict: Dict[str, Any] = cast(Dict[str, Any], kpi_data)
                value: Optional[float] = None
                raw_value: Any = kpi_dict.get('value')
                if isinstance(raw_value, (int, float)):
                    value = float(raw_value)

                if value is not None:
                    # Check: No negative days
                    passed, msg, severity = self.validate_no_negative_days(kpi_id, value)
                    validation_summary['checks'].append({
                        'rule': f'{kpi_id}_no_negative_days',
                        'passed': passed,
                        'message': msg,
                        'severity': severity
                    })
                    if severity in ['FAIL', 'FLAG']:
                        validation_summary['requires_review'] = True
                        validation_summary['flagged_items'].append(kpi_id)
                    
                    # Check: Percentage range
                    passed, msg, severity = self.validate_percentage_range(kpi_id, value)
                    validation_summary['checks'].append({
                        'rule': f'{kpi_id}_percentage_range',
                        'passed': passed,
                        'message': msg,
                        'severity': severity
                    })
                    if severity == 'FAIL':
                        validation_summary['overall_status'] = 'FAIL'
                    if severity in ['FAIL', 'FLAG']:
                        validation_summary['requires_review'] = True
                    
                    # Check: Against target
                    kpi_config: Dict[str, Any] = next(
                        (k for k in self.kpi_config.get('kpis', []) if k.get('id') == kpi_id),
                        cast(Dict[str, Any], {}),
                    )
                    if isinstance(kpi_config.get('target'), dict):
                        target_def: Dict[str, Any] = cast(Dict[str, Any], kpi_config['target'])
                        period = report_data.get('period', 'unknown')
                        passed, msg, severity = self.validate_kpi_output(
                            kpi_id, value, period, target_def
                        )
                        validation_summary['checks'].append({
                            'rule': f'{kpi_id}_target_compliance',
                            'passed': passed,
                            'message': msg,
                            'severity': severity
                        })
                        if severity == 'FLAG':
                            validation_summary['requires_review'] = True
                            validation_summary['flagged_items'].append(f"{kpi_id}_deviation")
        
        # Check 5: AI confidence (if AI-generated)
        if is_ai_generated:
            confidence = report_data.get('ai_confidence')
            passed, msg, severity = self.validate_ai_confidence(confidence)
            validation_summary['checks'].append({
                'rule': 'ai_confidence',
                'passed': passed,
                'message': msg,
                'severity': severity
            })
            if severity == 'FLAG':
                validation_summary['requires_review'] = True
        
        return validation_summary
    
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
    
    def log_validation(self, validation_result: ValidationSummary, 
                       report_id: Optional[str] = None) -> str:
        """
        Log validation results to file.
        
        Returns:
            Path to validation log file
        """
        if not report_id:
            report_id = datetime.now().strftime('%Y%m%d_%H%M%S')
        
        log_file = os.path.join(self.logging_dir, f'validation_{report_id}.json')
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(validation_result, f, indent=2)
        
        return log_file
    
    def get_validation_summary(self, validation_result: Dict[str, Any]) -> str:
        """Generate human-readable validation summary."""
        checks = validation_result.get('checks', [])
        passed = sum(1 for c in checks if c.get('passed'))
        total = len(checks)
        
        summary = f"""
=== KPI VALIDATION REPORT ===
Timestamp: {validation_result.get('timestamp')}
AI Generated: {validation_result.get('is_ai_generated')}
Overall Status: {validation_result.get('overall_status')}
Requires Review: {validation_result.get('requires_review')}

RESULTS: {passed}/{total} checks passed

"""
        for check in checks:
            summary += f"{check['message']}\n"
        
        if validation_result.get('flagged_items'):
            summary += f"\nFLAGGED ITEMS: {', '.join(validation_result['flagged_items'])}\n"
        
        return summary


def validate_baseline_comparison(current_kpis: Dict[str, float], 
                                baseline_kpis: Dict[str, float],
                                tolerance_pct: float = 10.0) -> Dict[str, Any]:
    """
    Compare current KPIs against baseline/previous period.
    
    Args:
        current_kpis: Current period KPI values
        baseline_kpis: Baseline/previous period KPI values
        tolerance_pct: Acceptable deviation percentage
    
    Returns:
        Comparison results
    """
    comparison: Dict[str, Any] = {
        'timestamp': datetime.now().isoformat(),
        'kpi_comparisons': [],
        'significant_changes': [],
        'within_tolerance': True
    }
    
    for kpi_id, current_val in current_kpis.items():
        baseline_val = baseline_kpis.get(kpi_id, 0)
        
        if baseline_val == 0:
            pct_change = 0
        else:
            pct_change = ((current_val - baseline_val) / baseline_val) * 100
        
        within_tolerance = abs(pct_change) <= tolerance_pct
        
        comparison['kpi_comparisons'].append({
            'kpi_id': kpi_id,
            'baseline': baseline_val,
            'current': current_val,
            'pct_change': round(pct_change, 2),
            'within_tolerance': within_tolerance
        })
        
        if not within_tolerance:
            comparison['significant_changes'].append(kpi_id)
            comparison['within_tolerance'] = False
    
    return comparison
