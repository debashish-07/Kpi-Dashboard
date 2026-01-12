"""
Power BI Data Export and Aggregation Layer
Exports aggregated KPI data in formats suitable for Power BI ingestion and integration.
"""

import json
import os
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any, Optional, Callable, cast


class PowerBIExporter:
    """Handles KPI data export and aggregation for Power BI integration."""
    
    def __init__(self, export_dir: str = 'reports/powerbi_export'):
        """
        Initialize Power BI exporter.
        
        Args:
            export_dir: Directory for Power BI export files
        """
        self.export_dir = export_dir
        os.makedirs(export_dir, exist_ok=True)
        
        self.kpi_exports: List[Dict[str, Any]] = []
        self.metadata: Dict[str, Any] = {
            'last_export': None,
            'export_count': 0,
            'data_quality': {}
        }
    
    def aggregate_kpi_data(self, kpi_records: List[Dict[str, Any]], 
                          period_type: str = 'month') -> pd.DataFrame:
        """
        Aggregate KPI records into Power BI-compatible format.
        
        Args:
            kpi_records: List of KPI records with id, value, timestamp
            period_type: 'day', 'month', 'quarter', 'year'
        
        Returns:
            Aggregated DataFrame ready for Power BI
        """
        df = pd.DataFrame(kpi_records)
        
        # Ensure timestamp column exists
        if 'timestamp' not in df.columns and 'date' in df.columns:
            df['timestamp'] = pd.to_datetime(df['date'])  # type: ignore[arg-type]
        elif 'timestamp' in df.columns:
            df['timestamp'] = pd.to_datetime(df['timestamp'])  # type: ignore[arg-type]
        else:
            df['timestamp'] = datetime.now()
        
        # Extract period components
        df['year'] = df['timestamp'].dt.year  # type: ignore[attr-defined]
        df['month'] = df['timestamp'].dt.month  # type: ignore[attr-defined]
        df['quarter'] = df['timestamp'].dt.quarter  # type: ignore[attr-defined]
        df['week'] = df['timestamp'].dt.isocalendar().week  # type: ignore[attr-defined]
        df['day_of_week'] = df['timestamp'].dt.day_name()  # type: ignore[attr-defined]
        
        # Create readable period labels
        df['month_label'] = df['timestamp'].dt.strftime('%B')  # type: ignore[attr-defined]
        df['quarter_label'] = 'Q' + df['quarter'].astype(str) + ' ' + df['year'].astype(str)
        
        # Ensure numeric values
        if 'value' in df.columns:
            df['value'] = pd.to_numeric(df['value'], errors='coerce')  # type: ignore[arg-type]
        
        return df
    
    def create_kpi_fact_table(self, kpi_data: List[Dict[str, Any]], 
                             kpi_config: Dict[str, Any]) -> pd.DataFrame:
        """
        Create fact table for KPI values (Slowly Changing Dimension).
        
        Args:
            kpi_data: List of KPI records
            kpi_config: KPI configuration with metadata
        
        Returns:
            Fact table DataFrame
        """
        aggregated = self.aggregate_kpi_data(kpi_data)
        
        # Add KPI metadata from config
        kpi_lookup = {kpi['id']: kpi for kpi in kpi_config.get('kpis', [])}
        
        aggregated['kpi_name'] = aggregated['kpi_id'].map(
            lambda x: kpi_lookup.get(x, {}).get('name', x)
        )
        aggregated['uom'] = aggregated['kpi_id'].map(
            lambda x: kpi_lookup.get(x, {}).get('uom', 'units')
        )
        aggregated['target_value'] = aggregated['kpi_id'].map(
            lambda x: kpi_lookup.get(x, {}).get('target', {}).get('value', None)
        )
        aggregated['target_operator'] = aggregated['kpi_id'].map(
            lambda x: kpi_lookup.get(x, {}).get('target', {}).get('operator', '>=')
        )
        
        # Calculate variance from target
        aggregated['variance_from_target'] = aggregated['value'] - aggregated['target_value']

        aggregated['target_met'] = pd.Series(
            [
                self._check_target(actual, operator, target)  # type: ignore[arg-type]
                for actual, operator, target in zip(
                    aggregated['value'], aggregated['target_operator'], aggregated['target_value']
                )
            ]
        )
        
        # Add record metadata
        aggregated['loaded_date'] = datetime.now()
        def _record_key(row: pd.Series) -> str:
            kpi_id = row.get('kpi_id')
            timestamp = row['timestamp']
            return f"{kpi_id}_{timestamp.strftime('%Y%m%d')}"

        aggregated['record_key'] = cast(pd.Series, aggregated.apply(  # type: ignore[call-arg]
            _record_key,
            axis=1
        ))  # type: ignore[arg-type, misc]
        
        # Select and reorder columns for Power BI
        powerbi_columns = [
            'record_key', 'kpi_id', 'kpi_name', 'value', 'uom',
            'target_value', 'target_operator', 'variance_from_target', 'target_met',
            'timestamp', 'year', 'month', 'quarter', 'week', 'month_label', 'quarter_label',
            'day_of_week', 'loaded_date'
        ]
        
        return aggregated[[col for col in powerbi_columns if col in aggregated.columns]]
    
    def create_trend_table(self, kpi_data: List[Dict[str, Any]]) -> pd.DataFrame:
        """
        Create trend analysis table for period-over-period comparison.
        
        Args:
            kpi_data: List of KPI records across periods
        
        Returns:
            Trend DataFrame with changes and trends
        """
        aggregated = self.aggregate_kpi_data(kpi_data)
        
        # Sort by KPI and timestamp
        aggregated = aggregated.sort_values(['kpi_id', 'timestamp'])  # type: ignore[arg-type]
        
        # Calculate period-over-period changes
        aggregated['prior_value'] = aggregated.groupby('kpi_id')['value'].shift(1)  # type: ignore[arg-type]
        aggregated['change'] = aggregated['value'] - aggregated['prior_value']
        aggregated['pct_change'] = (aggregated['change'] / aggregated['prior_value'] * 100).round(2)
        
        # Calculate moving averages (3-period and 12-period)
        aggregated['ma_3_period'] = aggregated.groupby('kpi_id')['value'].transform(  # type: ignore[call-arg]
            lambda x: x.rolling(window=3, min_periods=1).mean()
        ).round(2)  # type: ignore[arg-type, misc]
        
        aggregated['ma_12_period'] = aggregated.groupby('kpi_id')['value'].transform(  # type: ignore[call-arg]
            lambda x: x.rolling(window=12, min_periods=1).mean()
        ).round(2)  # type: ignore[arg-type, misc]
        
        # Trend direction
        def get_trend(prior: float | int | None, current: float | int | None) -> str:
            if prior is None or current is None or pd.isna(prior) or pd.isna(current) or prior == 0:
                return 'stable'
            change = ((float(current) - float(prior)) / float(prior)) * 100
            if change > 5:
                return 'improving'
            elif change < -5:
                return 'declining'
            else:
                return 'stable'

        def _trend(row: pd.Series) -> str:
            return get_trend(row.get('prior_value'), row.get('value'))
        
        aggregated['trend'] = cast(pd.Series, aggregated.apply(  # type: ignore[call-arg]
            _trend,
            axis=1
        ))  # type: ignore[arg-type, misc]
        
        return aggregated
    
    def create_alert_table(self, kpi_data: List[Dict[str, Any]], 
                          kpi_config: Dict[str, Any],
                          alert_rules: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
        """
        Create alert/exception table for flagged items.
        
        Args:
            kpi_data: KPI records
            kpi_config: KPI configuration
            alert_rules: Custom alert thresholds
        
        Returns:
            Alert DataFrame with severity
        """
        if alert_rules is None:
            alert_rules = {'deviation_threshold': 10, 'min_confidence': 0.7}
        
        df = self.aggregate_kpi_data(kpi_data)
        kpi_lookup = {kpi['id']: kpi for kpi in kpi_config.get('kpis', [])}

        alerts: List[Dict[str, Any]] = []

        for _, row in df.iterrows():
            kpi_meta = kpi_lookup.get(row.get('kpi_id'), {})
            target = kpi_meta.get('target', {})

            value = row.get('value')

            if pd.isna(value):
                alerts.append({
                    'timestamp': row['timestamp'],
                    'kpi_id': row.get('kpi_id'),
                    'alert_type': 'MISSING_VALUE',
                    'severity': 'CRITICAL',
                    'message': f"Missing value for {row.get('kpi_id')}"
                })
                continue

            if isinstance(value, (int, float)) and value < 0 and kpi_meta.get('uom') == 'days':
                alerts.append({
                    'timestamp': row['timestamp'],
                    'kpi_id': row.get('kpi_id'),
                    'alert_type': 'INVALID_VALUE',
                    'severity': 'CRITICAL',
                    'message': 'Negative duration not allowed'
                })

            if kpi_meta.get('uom') == 'pct' and isinstance(value, (int, float)) and (value < 0 or value > 100):
                alerts.append({
                    'timestamp': row['timestamp'],
                    'kpi_id': row.get('kpi_id'),
                    'alert_type': 'OUT_OF_RANGE',
                    'severity': 'CRITICAL',
                    'message': f"Percentage out of range: {value}%"
                })

            if target:
                target_val = target.get('value')
                operator = target.get('operator', '>=')

                if not self._check_target(value, operator, target_val):
                    deviation = abs(value - target_val) / target_val * 100 if target_val not in (0, None) else 0
                    if deviation > alert_rules['deviation_threshold']:
                        alerts.append({
                            'timestamp': row['timestamp'],
                            'kpi_id': row.get('kpi_id'),
                            'alert_type': 'TARGET_DEVIATION',
                            'severity': 'HIGH',
                            'message': f"Deviates {deviation:.1f}% from target",
                            'deviation_pct': round(deviation, 2)
                        })

        return pd.DataFrame(alerts) if alerts else pd.DataFrame()
    
    def export_to_csv(self, data: pd.DataFrame, table_name: str) -> str:
        """
        Export DataFrame to CSV format.
        
        Args:
            data: DataFrame to export
            table_name: Name for the export file
        
        Returns:
            Path to exported CSV file
        """
        csv_file = os.path.join(self.export_dir, f'{table_name}.csv')
        data.to_csv(csv_file, index=False, encoding='utf-8')
        return csv_file
    
    def export_to_json(self, data: pd.DataFrame, table_name: str, 
                      orient: str = 'records') -> str:
        """
        Export DataFrame to JSON format.
        
        Args:
            data: DataFrame to export
            table_name: Name for the export file
            orient: JSON orientation ('records', 'split', 'index')
        
        Returns:
            Path to exported JSON file
        """
        json_file = os.path.join(self.export_dir, f'{table_name}.json')
        data.to_json(json_file, orient=orient, date_format='iso', indent=2)  # type: ignore[arg-type]
        return json_file
    
    def export_powerbi_dataset(self, kpi_data: List[Dict[str, Any]],
                              kpi_config: Dict[str, Any],
                              export_format: str = 'csv',
                              include_trends: bool = True,
                              include_alerts: bool = True) -> Dict[str, str]:
        """
        Complete Power BI dataset export with all tables.
        
        Args:
            kpi_data: KPI records to export
            kpi_config: KPI configuration
            export_format: 'csv', 'json', or 'both'
            include_trends: Include trend analysis table
            include_alerts: Include alert table
        
        Returns:
            Dictionary with paths to exported files
        """
        export_files: Dict[str, str] = {}
        
        # Create fact table
        fact_table = self.create_kpi_fact_table(kpi_data, kpi_config)
        if export_format in ['csv', 'both']:
            export_files['fact_table_csv'] = self.export_to_csv(fact_table, 'kpi_fact_table')
        if export_format in ['json', 'both']:
            export_files['fact_table_json'] = self.export_to_json(fact_table, 'kpi_fact_table')
        
        # Create and export trend table
        trend_table = None
        if include_trends:
            trend_table = self.create_trend_table(kpi_data)
            if export_format in ['csv', 'both']:
                export_files['trend_table_csv'] = self.export_to_csv(trend_table, 'kpi_trends')
            if export_format in ['json', 'both']:
                export_files['trend_table_json'] = self.export_to_json(trend_table, 'kpi_trends')
        
        # Create and export alert table
        alert_table = None
        if include_alerts:
            alert_table = self.create_alert_table(kpi_data, kpi_config)
            if not alert_table.empty:
                if export_format in ['csv', 'both']:
                    export_files['alert_table_csv'] = self.export_to_csv(alert_table, 'kpi_alerts')
                if export_format in ['json', 'both']:
                    export_files['alert_table_json'] = self.export_to_json(alert_table, 'kpi_alerts')
        
        # Export metadata
        metadata: Dict[str, Any] = {
            'export_timestamp': datetime.now().isoformat(),
            'export_format': export_format,
            'total_records': len(kpi_data),
            'files': export_files,
            'tables': {
                'fact_table': len(fact_table),
                'trend_table': len(trend_table) if trend_table is not None else 0,
                'alert_table': len(alert_table) if alert_table is not None else 0
            }
        }
        
        metadata_file = os.path.join(self.export_dir, 'export_metadata.json')
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, indent=2)
        
        export_files['metadata'] = metadata_file
        self.metadata['last_export'] = datetime.now()
        self.metadata['export_count'] += 1
        
        return export_files
    
    def create_dimension_table(self, kpi_config: Dict[str, Any]) -> pd.DataFrame:
        """
        Create KPI dimension table for Power BI lookup.
        
        Returns:
            Dimension DataFrame
        """
        dimensions: List[Dict[str, Any]] = []
        
        for kpi in kpi_config.get('kpis', []):
            dimension: Dict[str, Any] = {
                'kpi_id': kpi['id'],
                'kpi_name': kpi['name'],
                'description': kpi.get('description', ''),
                'source': kpi.get('source', ''),
                'unit_of_measure': kpi.get('uom', ''),
                'target_value': kpi.get('target', {}).get('value'),
                'target_operator': kpi.get('target', {}).get('operator', '>='),
                'calculation': kpi.get('calculation', ''),
                'ai_enabled': kpi.get('ai', {}).get('enabled', False),
                'ai_trigger': kpi.get('ai', {}).get('trigger', 'manual'),
                'periods': ', '.join(kpi.get('periods', [])),
            }
            dimensions.append(dimension)  # type: ignore[arg-type]
        
        return pd.DataFrame(dimensions)
    
    def export_dimensions(self, kpi_config: Dict[str, Any], 
                         export_format: str = 'csv') -> Dict[str, str]:
        """
        Export dimension tables for Power BI.
        
        Args:
            kpi_config: KPI configuration
            export_format: 'csv', 'json', or 'both'
        
        Returns:
            Paths to exported dimension files
        """
        export_files: Dict[str, str] = {}
        
        dim_kpi = self.create_dimension_table(kpi_config)
        
        if export_format in ['csv', 'both']:
            export_files['dimension_kpi_csv'] = self.export_to_csv(dim_kpi, 'dim_kpi')
        if export_format in ['json', 'both']:
            export_files['dimension_kpi_json'] = self.export_to_json(dim_kpi, 'dim_kpi')
        
        return export_files
    
    def _check_target(self, actual: float, operator: str, target: float) -> bool:
        """Helper to check operator condition."""
        if pd.isna(actual) or pd.isna(target):
            return False
        
        operators: Dict[str, Callable[[float, float], bool]] = {
            '>=': lambda a, t: a >= t,
            '<=': lambda a, t: a <= t,
            '>': lambda a, t: a > t,
            '<': lambda a, t: a < t,
            '==': lambda a, t: a == t,
        }
        return operators.get(operator, lambda a, t: True)(actual, target)  # type: ignore[arg-type]
    
    def create_refresh_script(self, connection_config: Dict[str, Any]) -> str:
        """
        Generate Power BI refresh script/documentation.
        
        Args:
            connection_config: Data source connection details
        
        Returns:
            Path to generated script
        """
        script_content = f"""
# Power BI Data Refresh Script
# Generated: {datetime.now().isoformat()}

## Data Source Configuration
Connection Type: {connection_config.get('type', 'CSV/JSON')}
Source Location: {connection_config.get('location', 'reports/powerbi_export')}
Refresh Frequency: {connection_config.get('frequency', 'Daily')}

## Expected Tables
- kpi_fact_table: Main KPI fact table with targets and variance
- kpi_trends: Trend analysis with period-over-period changes
- kpi_alerts: Exception alerts and violations
- dim_kpi: KPI dimension table with metadata

## Refresh Instructions

### Option 1: CSV Import (Power BI Desktop)
1. Home → Get Data → Text/CSV
2. Select kpi_fact_table.csv
3. Configure as scheduled refresh in Power BI Service
4. Set refresh schedule (recommend daily after KPI generation)

### Option 2: REST API Integration
1. Use Power BI REST API to import from /reports/powerbi_export
2. Configure authentication in gateway
3. Set incremental refresh on timestamp field

### Option 3: Python Script Integration
```python
from powerbi_exporter import PowerBIExporter
import json

with open('config/kpi_config.json') as f:
    kpi_config = json.load(f)

exporter = PowerBIExporter()
kpi_data = load_kpi_data()  # Your data loading logic
files = exporter.export_powerbi_dataset(kpi_data, kpi_config, export_format='csv')
# Files are ready in reports/powerbi_export/
```

## Power BI Model Design

### Relationships
- fact_table [kpi_id] -> dim_kpi [kpi_id]

### Calculated Measures
- Total KPIs = COUNTA(fact_table[kpi_id])
- Target Met % = DIVIDE(COUNTIF(fact_table[target_met], TRUE), COUNTA(fact_table[target_met]))
- Avg Variance = AVERAGE(fact_table[variance_from_target])

### Recommended Visuals
1. KPI Card: Current value with target comparison
2. Line Chart: Trends with moving averages
3. Table: Alert summary
4. Gauge: % of targets met

## Data Validation
- Check for missing values: kpi_fact_table[value] ISBLANK()
- Verify date ranges: MIN/MAX of timestamp fields
- Validate UOM consistency: Compare to dim_kpi
"""
        
        script_file = os.path.join(self.export_dir, 'powerbi_refresh_guide.md')
        with open(script_file, 'w', encoding='utf-8') as f:
            f.write(script_content)
        
        return script_file
