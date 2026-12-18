# Lab 1.4 — Building Quality Gates

## Context

Northpeak Outfitters has had three data quality incidents this quarter:

1. **The Stale Catalog**: Product data from a backup table was 3 months old, causing recommendations for discontinued products.
2. **The Half-Sync**: API rate limiting caused only 10% of orders to sync, biasing analytics.
3. **The Discount Bug**: A pricing system error created -20% discounts (customers paid 120% of price).

Your task is to build quality gates that would have caught each incident. The gates must follow the "fail closed" principle: when in doubt, block the data.

## Tasks

### Task 1: Implement FreshnessCheck

Complete the `FreshnessCheck` class in `modules/L1/quality/lab/quality_gate.py`. The check should:
- Accept `max_age` (timedelta), `timestamp_col` (string), and optional `reference_time`
- Return `CheckResult` with `passed=True` only if the most recent timestamp is within `max_age` of reference time
- Handle missing columns and empty DataFrames gracefully

### Task 2: Implement VolumeCheck

Complete the `VolumeCheck` class. The check should:
- Accept `min_rows` (int) and optional `max_drop_pct` and `previous_count`
- Fail if row count is below `min_rows`
- Fail if row count dropped by more than `max_drop_pct` compared to `previous_count`

### Task 3: Implement BusinessRuleCheck

Complete the `BusinessRuleCheck` class. The check should:
- Accept a `name`, a Polars `expr` that evaluates to boolean, and optional `description`
- Identify rows where the expression is False or null (violations)
- Return `failed_rows` list with indices of violating rows

### Task 4: Implement QualityGate

Complete the `QualityGate` class with `run()` method. The gate should:
- Run all checks on the DataFrame
- Return `GateResult` with:
  - `passed=True` only if all checks pass (when `fail_action=BLOCK`)
  - For `QUARANTINE`: split data into clean and quarantined rows
  - `quarantine_reasons` mapping row indices to check names that failed

---

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| FreshnessCheck blocks stale data | `test_freshness_blocks_stale` | 15 |
| FreshnessCheck passes fresh data | `test_freshness_passes_fresh` | 10 |
| VolumeCheck blocks low row count | `test_volume_blocks_low_count` | 10 |
| VolumeCheck blocks excessive drop | `test_volume_blocks_drop` | 10 |
| BusinessRuleCheck identifies violations | `test_business_rule_violations` | 15 |
| BusinessRuleCheck returns failed row indices | `test_business_rule_failed_rows` | 10 |
| QualityGate blocks with any failure | `test_gate_blocks_bad_batch` | 15 |
| QualityGate quarantines correctly | `test_quarantine_separates_rows` | 15 |

**Total: 100 points**

---

## How to Run

```bash
# Run all lab tests
make lab M=1.4

# Run with verbose output
uv run pytest modules/L1/quality/lab/tests/ -v

# Run a specific test
uv run pytest modules/L1/quality/lab/tests/test_quality_gate.py::test_gate_blocks_bad_batch -v
```

---

## Common Errors and What They Mean

### `AttributeError: 'NoneType' object has no attribute 'total_seconds'`

**Meaning**: The timestamp column contains null values or the max() returned None.

**Fix**: Check if the DataFrame is empty or if the column exists before computing the max.

### `TypeError: unsupported operand type(s) for -: 'datetime.datetime' and 'Date'`

**Meaning**: Polars `Date` and Python `datetime` have different types.

**Fix**: Convert Polars dates to datetime or use Polars time operations consistently.

### `KeyError: '__check__'`

**Meaning**: The business rule expression failed to evaluate.

**Fix**: Ensure the expression references columns that exist in the DataFrame.

### `AssertionError: Expected gate to block but it passed`

**Meaning**: Your gate returned `passed=True` when checks failed.

**Fix**: Check your fail_action logic — BLOCK should fail if any check fails.

---

## Stretch Goals (Ungraded)

1. **SchemaCheck**: Implement a check that validates column types match expectations
2. **Custom Messages**: Add context-specific error messages to help debug failures
3. **Metrics**: Track and return timing for each check
4. **Composite Rules**: Support AND/OR combinations of business rules
