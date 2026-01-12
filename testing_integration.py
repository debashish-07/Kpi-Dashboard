"""
KPI Testing & Validation Integration Example
Demonstrates how to use the validation, logging, and Power BI systems together.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Any, Optional

# Import the three systems
from kpi_validation import KPIValidator, validate_baseline_comparison
from test_logger import TestLogger, TestStatus
from powerbi_exporter import PowerBIExporter


def run_comprehensive_testing_pipeline(kpi_report: Dict[str, Any],
                                       previous_report: Optional[Dict[str, Any]] = None,
                                       kpi_config_path: str = 'config/kpi_config.json') -> Dict[str, Any]:
    """
    Run complete testing, validation, and export pipeline.
    
    Args:
        kpi_report: Current KPI report data
        previous_report: Previous period report for baseline comparison
        kpi_config_path: Path to KPI configuration
    
    Returns:
        Complete test and validation summary
    """
    
    # 1. Initialize systems
    print("🔧 Initializing validation systems...")
    validator = KPIValidator(kpi_config_path)
    test_logger = TestLogger()
    
    with open(kpi_config_path, 'r') as f:
        kpi_config = json.load(f)
    
    # 2. Start test session
    session_id = test_logger.start_test_session(
        session_name="KPI Validation & Testing Pipeline",
        description=f"Comprehensive testing for period {kpi_report.get('period', 'unknown')}"
    )
    print(f"✓ Test session started: {session_id}")
    
    # 3. PHASE 1: Rule-Based Output Validation
    print("\n📋 PHASE 1: Rule-Based Output Validation")
    validation_result = validator.validate_report(
        kpi_report,
        is_ai_generated=kpi_report.get('ai_generated', False)
    )
    
    # Log validation results
    for check in validation_result.get('checks', []):
        status_map = {
            'PASS': TestStatus.PASSED,
            'FAIL': TestStatus.FAILED,
            'FLAG': TestStatus.FLAGGED,
            'WARN': TestStatus.PASSED
        }
        
        test_logger.log_test(
            test_name=check['rule'],
            test_type='rule_validation',
            status=status_map.get(check['severity'], TestStatus.ERROR),
            message=check['message']
        )
    
    print(f"✓ Validation complete: {validation_result['overall_status']}")
    if validation_result['requires_review']:
        print(f"  ⚠ Review required for: {', '.join(validation_result['flagged_items'])}")
    
    # 4. PHASE 2: Baseline Comparison Testing (Optional)
    comparison: Dict[str, Any] = {}
    if previous_report:
        print("\n📊 PHASE 2: Baseline Comparison Testing")
        
        current_kpis: Dict[str, float] = {k: float(v.get('value', 0)) for k, v in kpi_report.get('kpis', {}).items()  # type: ignore[arg-type]
                       if isinstance(v, dict) and 'value' in v}
        baseline_kpis: Dict[str, float] = {k: float(v.get('value', 0)) for k, v in previous_report.get('kpis', {}).items()  # type: ignore[arg-type]
                        if isinstance(v, dict) and 'value' in v}
        
        comparison = validate_baseline_comparison(
            current_kpis,
            baseline_kpis,
            tolerance_pct=kpi_config.get('testing', {}).get('baselineComparisonTolerance', 10)
        )
        
        # Log baseline comparisons
        for comp in comparison['kpi_comparisons']:
            test_logger.log_baseline_comparison(
                period_id=kpi_report.get('period', 'unknown'),
                kpi_id=comp['kpi_id'],
                current_value=comp['current'],
                baseline_value=comp['baseline'],
                deviation_pct=comp['pct_change'],
                within_threshold=comp['within_tolerance']
            )
        
        print(f"✓ Baseline comparison complete")
        if comparison['significant_changes']:
            print(f"  ⚠ Significant changes in: {', '.join(comparison['significant_changes'])}")
    
    # 5. PHASE 3: Exception-Only Review Trigger
    print("\n🚨 PHASE 3: Exception Review Assessment")
    review_triggers: List[str] = []
    
    # Check low confidence
    if kpi_report.get('ai_generated') and kpi_report.get('ai_confidence', 1.0) < kpi_config['validation']['minAIConfidence']:
        review_triggers.append('low_confidence')
        test_logger.log_exception_review_required(
            exception_type='low_confidence',
            affected_kpis=list(kpi_report.get('kpis', {}).keys()),
            reason=f"AI confidence {kpi_report.get('ai_confidence', 0):.2f} below threshold {kpi_config['validation']['minAIConfidence']}"
        )
    
    # Check for flagged items from validation
    if validation_result.get('requires_review'):
        review_triggers.append('validation_flags')
    
    # Check significant baseline deviations
    if previous_report and comparison.get('significant_changes'):
        review_triggers.append('baseline_deviation')
    
    if review_triggers:
        print(f"⚠ Review triggers: {', '.join(review_triggers)}")
    else:
        print("✓ No exception review required - automated acceptance")
    
    # 6. PHASE 4: Power BI Data Export
    print("\n📈 PHASE 4: Power BI Data Export & Aggregation")
    exporter = PowerBIExporter()
    
    # Prepare KPI data for export
    kpi_export_data: List[Dict[str, Any]] = []
    for kpi_id, kpi_value in kpi_report.get('kpis', {}).items():
        if isinstance(kpi_value, dict):
            kpi_export_data.append({
                'kpi_id': kpi_id,
                'value': kpi_value.get('value'),  # type: ignore[misc]
                'timestamp': kpi_report.get('timestamp', datetime.now().isoformat()),
                'period': kpi_report.get('period'),
                'ai_generated': kpi_report.get('ai_generated', False)
            })
    
    # Export datasets
    export_config = kpi_config.get('powerbi', {})
    export_files = exporter.export_powerbi_dataset(
        kpi_data=kpi_export_data,
        kpi_config=kpi_config,
        export_format=export_config.get('exportFormat', 'csv'),
        include_trends=export_config.get('includeTrends', True),
        include_alerts=export_config.get('includeAlerts', True)
    )
    
    print(f"✓ Power BI export complete")
    print(f"  Files exported to: {exporter.export_dir}")
    for file_type, file_path in export_files.items():
        if file_path:
            print(f"    - {file_type}: {os.path.basename(file_path)}")
    
    # Export dimension tables
    dimension_files = exporter.export_dimensions(kpi_config, export_config.get('exportFormat', 'csv'))
    print(f"  Dimensions: {', '.join(os.path.basename(f) for f in dimension_files.values())}")
    
    # 7. Finalize test session
    print("\n📝 PHASE 5: Test Logging & Finalization")
    summary = test_logger.finalize_session()
    
    print(f"✓ Test session finalized")
    print(f"  Total tests: {summary['total_tests']}")
    print(f"  Passed: {summary['passed']} | Failed: {summary['failed']} | Flagged: {summary['flagged']}")
    print(f"  Pass rate: {summary['pass_rate']:.1f}%")
    
    # Save test logs
    session_file = test_logger.save_session()
    matrix_file = test_logger.export_test_matrix('csv')
    
    print(f"  Logs saved to: {session_file}")
    print(f"  Matrix exported to: {matrix_file}")
    
    # Print human-readable report
    print("\n" + test_logger.print_session_report())
    
    # 8. Compile final summary
    final_summary: Dict[str, Any] = {
        'session_id': session_id,
        'timestamp': datetime.now().isoformat(),
        'validation_result': validation_result,
        'test_summary': summary,
        'review_required': bool(review_triggers),
        'review_triggers': review_triggers,
        'export_files': export_files,
        'export_dir': exporter.export_dir
    }
    
    return final_summary


# Example usage
if __name__ == "__main__":
    # Sample KPI report
    sample_report: Dict[str, Any] = {
        'period': '2026-01',
        'timestamp': datetime.now().isoformat(),
        'ai_generated': True,
        'ai_confidence': 0.85,
        'kpis': {
            'work_order_ageing': {
                'value': 2.5,
                'target': 3,
                'unit': 'days'
            },
            'on_time_delivery': {
                'value': 96.5,
                'target': 95,
                'unit': '%'
            }
        }
    }
    
    # Sample baseline report
    baseline_report: Dict[str, Any] = {
        'period': '2025-12',
        'timestamp': (datetime.now()).isoformat(),
        'kpis': {
            'work_order_ageing': {
                'value': 3.2,
                'target': 3,
                'unit': 'days'
            },
            'on_time_delivery': {
                'value': 94.2,
                'target': 95,
                'unit': '%'
            }
        }
    }
    
    # Run the pipeline
    print("=" * 60)
    print("KPI TESTING & VALIDATION PIPELINE")
    print("=" * 60)
    
    result = run_comprehensive_testing_pipeline(
        sample_report,
        previous_report=baseline_report
    )
    
    # Save final summary
    summary_file = 'reports/testing_pipeline_summary.json'
    os.makedirs('reports', exist_ok=True)
    with open(summary_file, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"\n✓ Pipeline complete. Summary saved to: {summary_file}")
    print("\nNext Steps:")
    print("1. Review flagged items if review_required=True")
    print("2. Import CSV files from reports/powerbi_export/ into Power BI")
    print("3. Connect dimension tables (dim_kpi) for lookups")
    print("4. Configure Power BI refresh schedule")
