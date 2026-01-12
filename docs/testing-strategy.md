# Testing Strategy

## Testing Philosophy

**Rule-First, Test-Early**

The system prioritizes rule-based logic, which means:
- Deterministic results (same input = same output)
- Easier to test comprehensively
- AI tested only for edge cases

## Test Levels

### 1. Unit Tests (Rule Execution)
**Purpose**: Verify each calculation rule works correctly

**Examples:**
- On-Time Delivery rule with known dataset
- Work Order Ageing rule edge cases
- Threshold logic boundary testing

**Location:** `tests/test_kpi_rules.py`

### 2. Integration Tests (Data Flow)
**Purpose**: Verify end-to-end data transformations

**Scenarios:**
- CSV ingestion → Validation → Delta processing
- Complete KPI calculation pipeline
- Cache invalidation and refresh

**Location:** `tests/test_data_flow.py`

### 3. API Contract Tests
**Purpose**: Verify backend API responses

**Endpoints:**
- `/api/kpi/calculate` returns expected schema
- `/api/export/powerbi` generates valid CSV
- Error cases return proper status codes

**Location:** `tests/test_api_contracts.py`

### 4. UI Component Tests
**Purpose**: Verify React components render correctly

**Components:**
- Dashboard KPI cards display values
- Status indicators show correct color
- Confidence score label appears

**Location:** `src/components/__tests__/`

### 5. Performance Tests
**Purpose**: Verify optimizations work

**Metrics:**
- Delta processing: 70-90% fewer operations
- Report caching: TTL respected
- Large dataset (76K+ records) processes < 2 seconds

**Location:** `tests/test_performance.py`

### 6. AI Budget Tests
**Purpose**: Verify cost controls work

**Scenarios:**
- Rule-first: 99% of cases avoid AI
- Budget exceeded: Alert triggered
- Model tiering: Cheaper models used for edge cases

**Location:** `tests/test_ai_budget.py`

## Test Data

### Seed Data Sets

**Small** (100 orders)
- Fast iteration testing
- Edge case validation

**Medium** (10K orders)
- Performance baseline

**Large** (76K+ orders)
- Real-world scenario
- Stress testing

**Location:** `data/test_datasets/`

## Continuous Testing

### Before Each Commit
```bash
pytest tests/ -v
```

### Before Deployment
```bash
pytest tests/ -v --cov=src --cov=backend_modules
coverage report --fail-under=80
```

### Monitoring in Production
- **Health Check**: `/api/health` every 60 seconds
- **Data Validation**: Every CSV refresh cycle
- **AI Budget**: Alerting at 80% usage

## Test Success Criteria

✅ All unit tests pass
✅ Coverage > 80%
✅ No performance regressions
✅ AI budget within limits
✅ Manual smoke test passes

## Common Test Patterns

### Pattern 1: Rule Validation
```python
def test_otd_calculation():
    # Setup
    orders = load_test_data('orders_small.csv')
    
    # Execute
    result = calculate_otd(orders, month='2025-12')
    
    # Assert
    assert 94.5 <= result <= 95.5  # Expected range
    assert result_metadata['confidence'] > 0.95
```

### Pattern 2: Error Handling
```python
def test_missing_data_fallback():
    # Setup with incomplete data
    orders = load_test_data('orders_missing_dates.csv')
    
    # Execute
    result = calculate_otd(orders, month='2025-12')
    
    # Assert
    assert result_metadata['status'] == 'stale'
    assert result_metadata['confidence'] < 0.80
```

### Pattern 3: Performance Baseline
```python
def test_delta_processing_improvement():
    # First run: full calculation
    time_full = measure_calculation(full_dataset)
    
    # Second run: with cache (delta processing)
    time_delta = measure_calculation(full_dataset, use_cache=True)
    
    # Assert: 70-90% improvement
    assert time_delta < (time_full * 0.30)
```

## Regression Test Suite

Run after any code change:
```bash
# Quick smoke test (< 30 seconds)
pytest tests/ -m smoke

# Full regression (< 5 minutes)
pytest tests/ -v

# Include performance (< 10 minutes)
pytest tests/ -v --perf
```

## Debugging Failed Tests

1. **Check test data**: `data/test_datasets/`
2. **Review calculation logs**: `reports/test_logs/`
3. **Run in isolation**: `pytest tests/test_file.py::test_name -v`
4. **Enable debug output**: `pytest -vv --tb=long`
