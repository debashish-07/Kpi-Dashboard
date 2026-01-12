"""
Delta Processing & Report Caching System
Tracks processed data, detects changes, and reuses existing reports.
"""
# cspell:ignore tobytes regen

import json
import os
import hashlib
from datetime import datetime
from typing import Dict, Any, Optional, Tuple, List, cast
import pandas as pd  # type: ignore[import]


class DeltaProcessor:
    """Tracks and processes only new/changed ERP data."""
    
    def __init__(self, state_dir: str = '.delta_state'):
        """
        Initialize delta processor.
        
        Args:
            state_dir: Directory for state tracking files
        """
        self.state_dir = state_dir
        os.makedirs(state_dir, exist_ok=True)
        self.state_file = os.path.join(state_dir, 'delta_state.json')
        self.state: Dict[str, Any] = self._load_state()
    
    def _load_state(self) -> Dict[str, Any]:
        """Load state from disk."""
        if os.path.exists(self.state_file):
            with open(self.state_file, 'r') as f:
                return json.load(f)
        
        return {
            'last_processed': None,
            'datasets': {},
            'records_processed': 0
        }
    
    def _save_state(self) -> None:
        """Save state to disk."""
        with open(self.state_file, 'w') as f:
            json.dump(self.state, f, indent=2)
    
    def calculate_dataset_hash(self, df: pd.DataFrame) -> str:
        """
        Calculate hash of dataset for change detection.
        
        Args:
            df: DataFrame to hash
        
        Returns:
            SHA256 hash of data
        """
        # Get hash values and convert to bytes
        hash_values = pd.util.hash_pandas_object(df, index=True)
        data_bytes = hash_values.values.tobytes() if hasattr(hash_values.values, 'tobytes') else bytes(hash_values.values)  # type: ignore
        return hashlib.sha256(data_bytes).hexdigest()  # type: ignore[arg-type]
    
    def has_dataset_changed(self, dataset_name: str, df: pd.DataFrame) -> Tuple[bool, Dict[str, Any]]:
        """
        Check if dataset has changed since last processing.
        
        Args:
            dataset_name: Name of dataset (e.g., 'work_orders')
            df: Current dataset
        
        Returns:
            Tuple of (changed, details)
        """
        current_hash = self.calculate_dataset_hash(df)
        previous = self.state.get('datasets', {}).get(dataset_name, {})
        previous_hash = previous.get('hash')
        
        changed = current_hash != previous_hash
        
        details: Dict[str, Any] = {
            'dataset_name': dataset_name,
            'changed': changed,
            'current_hash': current_hash,
            'previous_hash': previous_hash,
            'record_count': len(df),
            'last_processed': previous.get('last_processed'),
            'checksum': current_hash[:8]  # Short checksum for logging
        }
        
        return changed, details
    
    def get_delta_records(self, dataset_name: str, df: pd.DataFrame, 
                         primary_key: str) -> pd.DataFrame:
        """
        Get only new/changed records since last processing.
        
        Args:
            dataset_name: Dataset name
            df: Full current dataset
            primary_key: Primary key column
        
        Returns:
            DataFrame of new/changed records only
        """
        previous = self.state.get('datasets', {}).get(dataset_name, {})
        
        if 'processed_ids' not in previous:
            # First time: all records are "new"
            return df
        
        processed_ids: List[str] = [str(pid) for pid in previous.get('processed_ids', [])]
        
        # Get records with IDs not in processed set
        primary_series: pd.Series = df[primary_key].astype(str)  # type: ignore[arg-type]
        mask: pd.Series = ~primary_series.isin(processed_ids)  # type: ignore[reportUnknownMemberType]
        delta_df: pd.DataFrame = cast(pd.DataFrame, df.loc[mask, :].copy())
        
        return delta_df
    
    def mark_processed(self, dataset_name: str, df: pd.DataFrame, 
                      primary_key: str) -> Dict[str, Any]:
        """
        Mark dataset as processed and store state.
        
        Args:
            dataset_name: Dataset name
            df: Processed dataset
            primary_key: Primary key column
        
        Returns:
            Processing summary
        """
        current_hash = self.calculate_dataset_hash(df)
        processed_ids = df[primary_key].astype(str).tolist()  # type: ignore[arg-type]
        
        self.state['datasets'][dataset_name] = {
            'hash': current_hash,
            'processed_ids': processed_ids,
            'record_count': len(df),
            'last_processed': datetime.now().isoformat()
        }
        
        self.state['last_processed'] = datetime.now().isoformat()
        self.state['records_processed'] = self.state.get('records_processed', 0) + len(df)
        
        self._save_state()
        
        return {
            'dataset_name': dataset_name,
            'records_marked': len(processed_ids),
            'hash': current_hash[:8],
            'timestamp': self.state['last_processed']
        }
    
    def get_processing_summary(self) -> Dict[str, Any]:
        """Get overall processing summary."""
        return {
            'last_processed': self.state.get('last_processed'),
            'total_records_processed': self.state.get('records_processed', 0),
            'datasets': {
                name: {
                    'record_count': data.get('record_count'),
                    'last_processed': data.get('last_processed'),
                    'checksum': data.get('hash', '')[:8]
                }
                for name, data in self.state.get('datasets', {}).items()
            }
        }


class ReportCache:
    """Smart report caching and reuse system."""
    
    def __init__(self, cache_dir: str = '.report_cache'):
        """
        Initialize report cache.
        
        Args:
            cache_dir: Directory for cached reports
        """
        self.cache_dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.index_file = os.path.join(cache_dir, 'cache_index.json')
        self.index = self._load_index()
        self.cache_ttl_hours = 24  # Default cache life
    
    def _load_index(self) -> Dict[str, Any]:
        """Load cache index from disk."""
        if os.path.exists(self.index_file):
            with open(self.index_file, 'r') as f:
                return json.load(f)
        
        return {'reports': {}, 'metadata': {}}
    
    def _save_index(self) -> None:
        """Save cache index to disk."""
        with open(self.index_file, 'w') as f:
            json.dump(self.index, f, indent=2)
    
    def get_cache_key(self, period: str, frequency: str, 
                     data_checksum: Optional[str] = None) -> str:
        """
        Generate cache key for report.
        
        Args:
            period: Reporting period (e.g., '2026-01')
            frequency: Report frequency (monthly, quarterly, annual)
            data_checksum: Optional checksum of input data
        
        Returns:
            Cache key
        """
        key_parts = [period, frequency]
        if data_checksum:
            key_parts.append(data_checksum[:8])
        
        key_str = '_'.join(key_parts)
        return hashlib.md5(key_str.encode()).hexdigest()
    
    def get_cached_report(self, period: str, frequency: str,
                         data_checksum: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Retrieve cached report if available and fresh.
        
        Args:
            period: Reporting period
            frequency: Report frequency
            data_checksum: Optional data checksum
        
        Returns:
            Cached report or None if expired/missing
        """
        cache_key = self.get_cache_key(period, frequency, data_checksum)
        cache_entry = self.index['reports'].get(cache_key)
        
        if not cache_entry:
            return None
        
        # Check if cache is still fresh
        created = datetime.fromisoformat(cache_entry['created_at'])
        age_hours = (datetime.now() - created).total_seconds() / 3600
        
        if age_hours > self.cache_ttl_hours:
            # Cache expired, remove it
            self._remove_cache_entry(cache_key)
            return None
        
        # Load cached report
        report_file = cache_entry['report_file']
        
        if not os.path.exists(report_file):
            # File missing, remove index entry
            self._remove_cache_entry(cache_key)
            return None
        
        with open(report_file, 'r') as f:
            if report_file.endswith('.csv'):
                result: Dict[str, Any] = pd.read_csv(report_file).to_dict(orient='list')  # type: ignore
                return result
            else:
                return json.load(f)
    
    def cache_report(self, period: str, frequency: str, 
                    report_data: Any, data_checksum: Optional[str] = None,
                    file_format: str = 'json') -> Tuple[str, Dict[str, Any]]:
        """
        Cache a generated report.
        
        Args:
            period: Reporting period
            frequency: Report frequency
            report_data: Report data (dict, DataFrame, etc.)
            data_checksum: Optional data checksum
            file_format: 'json' or 'csv'
        
        Returns:
            Tuple of (cache_key, metadata)
        """
        cache_key = self.get_cache_key(period, frequency, data_checksum)
        
        # Create filename
        filename = f"report_{cache_key}.{file_format}"
        report_file = os.path.join(self.cache_dir, filename)
        
        # Save report
        if file_format == 'csv' and isinstance(report_data, pd.DataFrame):
            report_data.to_csv(report_file, index=False)
        else:
            with open(report_file, 'w') as f:
                json.dump(report_data, f, indent=2)
        
        # Update index
        self.index['reports'][cache_key] = {
            'period': period,
            'frequency': frequency,
            'report_file': report_file,
            'created_at': datetime.now().isoformat(),
            'data_checksum': data_checksum,
            'format': file_format,
            'file_size_kb': os.path.getsize(report_file) / 1024
        }
        
        self._save_index()
        
        return cache_key, self.index['reports'][cache_key]
    
    def _remove_cache_entry(self, cache_key: str) -> None:
        """Remove expired cache entry."""
        if cache_key in self.index['reports']:
            entry = self.index['reports'][cache_key]
            
            # Delete file if exists
            if os.path.exists(entry['report_file']):
                os.remove(entry['report_file'])
            
            # Remove from index
            del self.index['reports'][cache_key]
            self._save_index()
    
    def clear_old_cache(self, max_age_hours: int = 72) -> int:
        """
        Clear cache entries older than specified age.
        
        Args:
            max_age_hours: Maximum cache age in hours
        
        Returns:
            Number of entries removed
        """
        removed = 0
        expired_keys: list[str] = []
        
        for cache_key, entry in list(self.index['reports'].items()):
            created = datetime.fromisoformat(entry['created_at'])
            age_hours = (datetime.now() - created).total_seconds() / 3600
            
            if age_hours > max_age_hours:
                expired_keys.append(cache_key)
        
        for cache_key in expired_keys:
            self._remove_cache_entry(cache_key)
            removed += 1
        
        return removed
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        total_size_kb = 0
        
        for entry in self.index['reports'].values():
            total_size_kb += entry.get('file_size_kb', 0)
        
        return {
            'cached_reports': len(self.index['reports']),
            'total_size_mb': round(total_size_kb / 1024, 2),
            'cache_location': self.cache_dir,
            'cache_ttl_hours': self.cache_ttl_hours
        }


class SmartReportGenerator:
    """Intelligent report generator with caching and delta processing."""
    
    def __init__(self, kpi_config: Dict[str, Any]):
        """
        Initialize smart report generator.
        
        Args:
            kpi_config: KPI configuration
        """
        self.kpi_config = kpi_config
        self.delta_processor = DeltaProcessor()
        self.report_cache = ReportCache()
    
    def should_regenerate_report(self, period: str, frequency: str,
                                 work_orders_df: pd.DataFrame,
                                 deliveries_df: pd.DataFrame) -> Tuple[bool, Dict[str, Any]]:
        """
        Determine if report needs regeneration or can be reused.
        
        Args:
            period: Reporting period
            frequency: Report frequency
            work_orders_df: Work orders data
            deliveries_df: Deliveries data
        
        Returns:
            Tuple of (needs_regen, analysis)
        """
        # Calculate data checksums
        wo_checksum = self.delta_processor.calculate_dataset_hash(work_orders_df)
        del_checksum = self.delta_processor.calculate_dataset_hash(deliveries_df)
        combined_checksum = hashlib.md5(
            (wo_checksum + del_checksum).encode()
        ).hexdigest()
        
        # Check for cached report
        cached = self.report_cache.get_cached_report(
            period, frequency, combined_checksum
        )
        
        analysis: Dict[str, Any] = {
            'period': period,
            'frequency': frequency,
            'cached_report_available': cached is not None,
            'data_checksums': {
                'work_orders': wo_checksum[:8],
                'deliveries': del_checksum[:8],
                'combined': combined_checksum[:8]
            }
        }
        
        if cached:
            analysis['action'] = 'REUSE_CACHED'
            analysis['cached_report'] = cached
            return False, analysis
        
        # Check for delta changes
        wo_changed, _wo_details = self.delta_processor.has_dataset_changed(
            'work_orders', work_orders_df
        )
        del_changed, _del_details = self.delta_processor.has_dataset_changed(
            'deliveries', deliveries_df
        )
        
        analysis['data_changes'] = {
            'work_orders_changed': wo_changed,
            'deliveries_changed': del_changed
        }
        
        if wo_changed or del_changed:
            analysis['action'] = 'REGENERATE'
            return True, analysis
        
        analysis['action'] = 'NO_CHANGES'
        return False, analysis
    
    def get_delta_for_ai_processing(self, work_orders_df: pd.DataFrame,
                                   deliveries_df: pd.DataFrame) -> Dict[str, pd.DataFrame]:
        """
        Get only new/changed records for AI processing.
        
        Args:
            work_orders_df: Full work orders dataset
            deliveries_df: Full deliveries dataset
        
        Returns:
            Dictionary with delta datasets
        """
        wo_primary_key = self.kpi_config['datasets']['work_orders'].get('primaryKey', 'work_order_number')
        del_primary_key = self.kpi_config['datasets']['sales_orders'].get('primaryKey', 'sales_order_number')
        
        return {
            'work_orders': self.delta_processor.get_delta_records(
                'work_orders', work_orders_df, wo_primary_key
            ),
            'deliveries': self.delta_processor.get_delta_records(
                'deliveries', deliveries_df, del_primary_key
            )
        }
