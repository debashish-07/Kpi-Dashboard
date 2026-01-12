"""
Test Logging Infrastructure for KPI Testing
Tracks all tests, results, and provides traceability for validation history.
"""

import json
import os
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional, TypedDict
from enum import Enum
import csv


class TestStatus(Enum):
    """Test result status enumeration."""
    PASSED = "PASSED"
    FAILED = "FAILED"
    FLAGGED = "FLAGGED"
    SKIPPED = "SKIPPED"
    ERROR = "ERROR"


class TestLogger:
    """Manages test execution logs and results."""

    class TestRecord(TypedDict):
        timestamp: str
        test_name: str
        test_type: str
        status: str
        message: str
        details: Dict[str, Any]

    class SessionSummary(TypedDict):
        total_tests: int
        passed: int
        failed: int
        flagged: int
        skipped: int
        errors: int
        pass_rate: float

    class TestSession(TypedDict):
        session_id: str
        session_name: str
        description: str
        started_at: str
        ended_at: Optional[str]
        tests: List['TestLogger.TestRecord']
        summary: 'TestLogger.SessionSummary'
    
    def __init__(self, log_dir: str = 'reports/test_logs'):
        """
        Initialize test logger.
        
        Args:
            log_dir: Directory to store test logs
        """
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        
        # Setup structured logging
        self.logger = logging.getLogger('KPI_Testing')
        if not self.logger.handlers:  # Only add handlers if not already configured
            self.logger.setLevel(logging.DEBUG)
            
            # File handler for structured logs
            handler = logging.FileHandler(
                os.path.join(log_dir, 'test_execution.log')
            )
            formatter = logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            self.logger.addHandler(handler)
        
        # In-memory test results
        self.test_session: TestLogger.TestSession = {
            'session_id': datetime.now().strftime('%Y%m%d_%H%M%S'),
            'session_name': '',
            'description': '',
            'started_at': datetime.now().isoformat(),
            'ended_at': None,
            'tests': [],
            'summary': {
                'total_tests': 0,
                'passed': 0,
                'failed': 0,
                'flagged': 0,
                'skipped': 0,
                'errors': 0,
                'pass_rate': 0.0,
            },
        }
    
    def start_test_session(self, session_name: str, description: str = "") -> str:
        """
        Start a new test session.
        
        Returns:
            Session ID
        """
        self.test_session = {
            'session_id': datetime.now().strftime('%Y%m%d_%H%M%S'),
            'session_name': session_name,
            'description': description,
            'started_at': datetime.now().isoformat(),
            'ended_at': None,
            'tests': [],
            'summary': {
                'total_tests': 0,
                'passed': 0,
                'failed': 0,
                'flagged': 0,
                'skipped': 0,
                'errors': 0,
                'pass_rate': 0.0,
            },
        }
        self.logger.info(f"TEST SESSION STARTED: {session_name}")
        return self.test_session['session_id']
    
    def log_test(self, test_name: str, test_type: str, status: TestStatus, 
                message: str, details: Optional[Dict[str, Any]] = None) -> TestRecord:
        """
        Log a single test result.
        
        Args:
            test_name: Name of the test
            test_type: Type of test (e.g., 'baseline_comparison', 'rule_validation')
            status: Test status (PASSED, FAILED, etc.)
            message: Human-readable result message
            details: Additional test details (optional)
        
        Returns:
            Logged test record
        """
        test_record: TestLogger.TestRecord = {
            'timestamp': datetime.now().isoformat(),
            'test_name': test_name,
            'test_type': test_type,
            'status': status.value,
            'message': message,
            'details': details or {}
        }
        
        self.test_session['tests'].append(test_record)
        
        # Log to file
        log_msg = f"[{test_type}] {test_name} - {status.value}: {message}"
        if status == TestStatus.PASSED:
            self.logger.info(log_msg)
        elif status == TestStatus.FAILED or status == TestStatus.ERROR:
            self.logger.error(log_msg)
        elif status == TestStatus.FLAGGED:
            self.logger.warning(log_msg)
        else:
            self.logger.debug(log_msg)
        
        return test_record
    
    def log_sample_validation(self, sample_id: str, kpi_id: str, 
                             calculated_value: float, expected_value: float,
                             tolerance: float, status: TestStatus) -> TestRecord:
        """
        Log sample-based manual validation.
        
        Args:
            sample_id: Identifier for the sample
            kpi_id: KPI identifier
            calculated_value: Value calculated by system
            expected_value: Expected/known value
            tolerance: Acceptable tolerance
            status: Validation status
        
        Returns:
            Validation record
        """
        variance = abs(calculated_value - expected_value) / expected_value * 100 if expected_value != 0 else 0
        
        message = f"Sample {sample_id}: {kpi_id} calculated={calculated_value:.2f}, expected={expected_value:.2f}, variance={variance:.2f}%"
        
        details: Dict[str, Any] = {
            'sample_id': sample_id,
            'kpi_id': kpi_id,
            'calculated_value': calculated_value,
            'expected_value': expected_value,
            'tolerance': tolerance,
            'actual_variance': round(variance, 2),
            'within_tolerance': variance <= tolerance
        }
        
        return self.log_test(f"sample_validation_{sample_id}", 'sample_validation', 
                    status, message, details)
    
    def log_rule_violation(self, rule_name: str, kpi_id: str, 
                          violation_reason: str, severity: str) -> TestRecord:
        """
        Log a rule validation violation.
        
        Args:
            rule_name: Name of the violated rule
            kpi_id: Affected KPI identifier
            violation_reason: Reason for violation
            severity: FAIL, FLAG, WARN
        
        Returns:
            Violation record
        """
        status_map = {
            'FAIL': TestStatus.FAILED,
            'FLAG': TestStatus.FLAGGED,
            'WARN': TestStatus.PASSED
        }
        
        status = status_map.get(severity, TestStatus.ERROR)
        
        return self.log_test(
            f"rule_{rule_name}",
            'rule_validation',
            status,
            f"{kpi_id}: {violation_reason}",
            {'rule_name': rule_name, 'kpi_id': kpi_id, 'severity': severity},
        )
    
    def log_baseline_comparison(self, period_id: str, kpi_id: str,
                               current_value: float, baseline_value: float,
                               deviation_pct: float, within_threshold: bool) -> TestRecord:
        """
        Log baseline comparison test.
        
        Args:
            period_id: Period identifier
            kpi_id: KPI identifier
            current_value: Current period value
            baseline_value: Baseline/previous period value
            deviation_pct: Deviation percentage
            within_threshold: Whether within acceptable threshold
        
        Returns:
            Comparison record
        """
        status = TestStatus.PASSED if within_threshold else TestStatus.FLAGGED
        
        message = f"Period {period_id}: {kpi_id} current={current_value:.2f}, baseline={baseline_value:.2f}, deviation={deviation_pct:.2f}%"
        
        details: Dict[str, Any] = {
            'period_id': period_id,
            'kpi_id': kpi_id,
            'current_value': current_value,
            'baseline_value': baseline_value,
            'deviation_pct': round(deviation_pct, 2),
            'within_threshold': within_threshold
        }
        
        return self.log_test(f"baseline_{period_id}_{kpi_id}", 'baseline_comparison',
                            status, message, details)
    
    def log_exception_review_required(self, exception_type: str, 
                                     affected_kpis: List[str], 
                                     reason: str) -> TestRecord:
        """
        Log when exception-only review is triggered.
        
        Args:
            exception_type: Type of exception (low_confidence, new_kpi, deviation)
            affected_kpis: List of affected KPI IDs
            reason: Detailed reason for review requirement
        
        Returns:
            Exception record
        """
        message = f"Exception review required: {exception_type} - {reason}"
        
        details: Dict[str, Any] = {
            'exception_type': exception_type,
            'affected_kpis': affected_kpis,
            'reason': reason
        }
        
        return self.log_test(f"exception_{exception_type}", 'exception_review',
                            TestStatus.FLAGGED, message, details)
    
    def finalize_session(self) -> SessionSummary:
        """
        Finalize test session and compute summary statistics.
        
        Returns:
            Session summary
        """
        tests = self.test_session['tests']

        summary: TestLogger.SessionSummary = {
            'total_tests': len(tests),
            'passed': sum(1 for t in tests if t['status'] == TestStatus.PASSED.value),
            'failed': sum(1 for t in tests if t['status'] == TestStatus.FAILED.value),
            'flagged': sum(1 for t in tests if t['status'] == TestStatus.FLAGGED.value),
            'skipped': sum(1 for t in tests if t['status'] == TestStatus.SKIPPED.value),
            'errors': sum(1 for t in tests if t['status'] == TestStatus.ERROR.value),
            'pass_rate': 0.0,
        }
        
        summary['pass_rate'] = float(summary['passed']) / summary['total_tests'] * 100 if summary['total_tests'] > 0 else 0.0
        
        self.test_session['summary'] = summary
        self.test_session['ended_at'] = datetime.now().isoformat()
        
        self.logger.info(f"TEST SESSION COMPLETED: {summary}")
        
        return summary
    
    def save_session(self) -> str:
        """
        Save test session to JSON file.
        
        Returns:
            Path to saved session file
        """
        session_file = os.path.join(
            self.log_dir,
            f"session_{self.test_session['session_id']}.json"
        )
        
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump(self.test_session, f, indent=2)
        
        return session_file
    
    def export_test_matrix(self, output_format: str = 'csv') -> str:
        """
        Export all tests in a given session to matrix format for analysis.
        
        Args:
            output_format: 'csv' or 'json'
        
        Returns:
            Path to exported file
        """
        tests = self.test_session['tests']
        
        if output_format == 'csv':
            csv_file = os.path.join(
                self.log_dir,
                f"test_matrix_{self.test_session['session_id']}.csv"
            )
            
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                fieldnames = ['timestamp', 'test_name', 'test_type', 'status', 'message']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for test in tests:
                    writer.writerow({
                        'timestamp': test['timestamp'],
                        'test_name': test['test_name'],
                        'test_type': test['test_type'],
                        'status': test['status'],
                        'message': test['message']
                    })
            
            return csv_file
        
        return ""
    
    def get_test_history(self, test_name_pattern: Optional[str] = None, 
                        limit: int = 100) -> List[TestRecord]:
        """
        Retrieve test history (can be extended to read from file).
        
        Args:
            test_name_pattern: Filter by test name pattern
            limit: Maximum number of records to return
        
        Returns:
            List of test records matching criteria
        """
        tests = self.test_session['tests']
        
        if test_name_pattern:
            tests = [t for t in tests if test_name_pattern in t['test_name']]
        
        return tests[:limit]
    
    def print_session_report(self) -> str:
        """
        Generate human-readable test session report.
        
        Returns:
            Formatted report string
        """
        summary = self.test_session['summary']
        tests = self.test_session['tests']
        
        report = f"""
╔════════════════════════════════════════════════════════════╗
║           KPI TEST SESSION REPORT                          ║
╚════════════════════════════════════════════════════════════╝

Session ID: {self.test_session.get('session_id')}
Session Name: {self.test_session.get('session_name', 'N/A')}
Started: {self.test_session.get('started_at')}
Ended: {self.test_session.get('ended_at', 'In Progress')}

SUMMARY STATISTICS
───────────────────
Total Tests: {summary.get('total_tests', 0)}
✓ Passed:    {summary.get('passed', 0)}
✗ Failed:    {summary.get('failed', 0)}
⚠ Flagged:   {summary.get('flagged', 0)}
○ Skipped:   {summary.get('skipped', 0)}
⚡ Errors:   {summary.get('errors', 0)}

Pass Rate: {summary.get('pass_rate', 0):.1f}%

TEST DETAILS
───────────────────
"""
        
        # Group tests by type
        test_types: Dict[str, List[TestLogger.TestRecord]] = {}
        for test in tests:
            test_type = test['test_type']
            if test_type not in test_types:
                test_types[test_type] = []
            test_types[test_type].append(test)
        
        for test_type, type_tests in test_types.items():
            report += f"\n{test_type.upper()}\n"
            for test in type_tests:
                status_symbol = {
                    'PASSED': '✓',
                    'FAILED': '✗',
                    'FLAGGED': '⚠',
                    'SKIPPED': '○',
                    'ERROR': '⚡'
                }.get(test['status'], '?')
                report += f"  {status_symbol} {test['test_name']}: {test['message']}\n"
        
        return report
