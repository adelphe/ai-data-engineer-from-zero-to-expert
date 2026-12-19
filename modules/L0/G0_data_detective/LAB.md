# Lab G0 — Data Detective

## Context

The Northpeak Outfitters data team needs you to profile a messy export before it goes to the board. The export was created hastily by joining orders, customers, and products into a single file. Your job is to find every issue and document them clearly.

This gate assessment tests your combined skills from L0:

- **0.2**: Python file handling and encoding
- **0.3**: Polars and SQL for data analysis
- **0.4**: Statistics for identifying anomalies
- **0.5**: Understanding how data quality affects AI
- **0.6**: Clear documentation

You'll work with a file containing approximately 2,000 rows with intentionally injected defects.

---

## Tasks

### Task 1: Profile Data Structure

Implement `profile_structure()` that analyzes the DataFrame structure and returns:

- Row count and column count
- Column names with their data types
- Estimated memory usage in bytes

**Test:** `test_profile_structure`

### Task 2: Analyze Completeness

Implement `profile_completeness()` that calculates the null percentage for each column. Return a dictionary mapping column names to their null rates (0-100).

**Test:** `test_profile_completeness`

### Task 3: Find Duplicate IDs

Implement `find_duplicate_ids()` that identifies rows with duplicate values in the specified ID column. Return:

- Count of duplicate rows
- List of duplicate ID values
- Sample of duplicate rows (first 5)

**Test:** `test_find_duplicates`

### Task 4: Detect Encoding Issues

Implement `find_encoding_issues()` that scans text columns for:

- Replacement characters (U+FFFD)
- Mojibake patterns (garbled text from encoding mismatches)
- Control characters that shouldn't appear in text

Return the count of rows with issues and example problematic values.

**Test:** `test_encoding_issues`

### Task 5: Check Business Rules

Implement `check_business_rules()` that validates:

1. **Positive prices**: All prices must be > 0
2. **Valid discounts**: Discounts must be between 0 and 0.4 (40%)
3. **Temporal ordering**: If `delivered_at` exists, it must be >= `created_at`
4. **Valid emails**: Email addresses must contain "@" and "."

Return a list of violations with rule name, count, and examples.

**Test:** `test_business_rules`

### Task 6: Find Statistical Outliers

Implement `find_outliers()` that identifies statistical outliers in numeric columns using the IQR method (values < Q1 - 1.5×IQR or > Q3 + 1.5×IQR).

Return outliers for the `total` column.

**Test:** `test_outliers`

### Task 7: Verify Findings with SQL

Implement `verify_with_sql()` that cross-checks at least one finding using DuckDB SQL queries. The function should:

1. Count duplicates using SQL
2. Compare with the Polars duplicate count
3. Return True if both methods find the same issue

**Test:** `test_sql_verification`

### Task 8: Generate Findings Report

Implement `generate_report()` that combines all analyses into a structured `FindingsReport` dataclass containing:

- Structure summary
- Completeness issues (columns with > 1% nulls)
- Duplicate count
- Encoding issue count
- Business rule violation summary
- Outlier count
- Overall health score (0-100)
- Recommendation: "safe", "review_needed", or "do_not_use"

Health score calculation:
- Start at 100
- Subtract 5 per column with > 5% nulls
- Subtract 10 for any duplicate IDs
- Subtract 5 per business rule violation type
- Subtract 2 per outlier (max -20)
- Subtract 10 for any encoding issues

Recommendation:
- score >= 80: "safe"
- score >= 50: "review_needed"
- score < 50: "do_not_use"

**Test:** `test_generate_report`, `test_report_recommendation`

---

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Structure profile returns correct row/column count | `test_profile_structure` | 10 |
| Completeness calculates null percentages correctly | `test_profile_completeness` | 10 |
| Duplicate detection finds all duplicates | `test_find_duplicates` | 15 |
| Encoding issues detected correctly | `test_encoding_issues` | 10 |
| All business rules checked | `test_business_rules` | 15 |
| Outliers identified using IQR method | `test_outliers` | 10 |
| SQL verification matches Polars results | `test_sql_verification` | 10 |
| Report combines all findings correctly | `test_generate_report` | 10 |
| Recommendation follows scoring rules | `test_report_recommendation` | 10 |

**Total: 100 points**

**Passing score: 70/100**

---

## How to Run

```bash
# Generate the messy test data (if not already present)
python -m modules.L0.G0_data_detective.lab.generate_data

# Run all lab tests
make lab M=G0

# Run specific test
pytest modules/L0/G0_data_detective/lab/tests/test_profiler.py::test_find_duplicates -v

# Check your grade
make grade M=G0

# Get hints (1=nudge, 2=approach, 3=near-solution)
make hint M=G0 N=1
```

---

## Starter Code

The starter code is in `modules/L0/G0_data_detective/lab/profiler.py`. Each function has a docstring explaining the expected input and output.

```python
# Example function signature
@dataclass
class FindingsReport:
    """Complete data profiling report."""

    structure: dict
    completeness_issues: list[str]
    duplicate_count: int
    encoding_issue_count: int
    business_rule_violations: list[dict]
    outlier_count: int
    health_score: int
    recommendation: str


def profile_structure(df: pl.DataFrame) -> dict:
    """Analyze DataFrame structure.

    Args:
        df: The DataFrame to profile.

    Returns:
        Dictionary with row_count, column_count, columns (name->dtype map),
        and memory_bytes.
    """
    # TODO: Implement this function
    # Test: test_profile_structure
    raise NotImplementedError("Implement profile_structure")
```

---

## Common Errors

### "AssertionError: Expected 47 duplicates, got 23"

You're counting unique duplicate IDs instead of all duplicate rows. Each duplicate ID can appear multiple times.

```python
# Wrong: counts unique IDs that have duplicates
df.group_by("id").agg(pl.len()).filter(pl.col("len") > 1).height

# Right: counts all rows with duplicate IDs
df.filter(pl.col("id").is_duplicated()).height
```

### "Null percentage is 0.023 instead of 2.3"

Remember to multiply by 100 to get a percentage:

```python
# Wrong
null_rate = df[col].null_count() / df.height

# Right
null_rate = (df[col].null_count() / df.height) * 100
```

### "Encoding issues not found"

Make sure you're checking string columns only, and looking for the right patterns:

```python
def has_encoding_issue(text: str | None) -> bool:
    if text is None:
        return False
    # Check for replacement character
    if "\ufffd" in text:
        return True
    # Check for common mojibake patterns
    if any(pattern in text for pattern in ["Ã¤", "Ã¶", "Ã¼", "â€"]):
        return True
    return False
```

### "IQR outliers not matching expected"

Make sure you're using the standard IQR formula:

```python
q1 = df[col].quantile(0.25)
q3 = df[col].quantile(0.75)
iqr = q3 - q1
lower_bound = q1 - 1.5 * iqr
upper_bound = q3 + 1.5 * iqr
```

### "SQL count doesn't match Polars count"

Remember that SQL `COUNT(*)` with `GROUP BY` and `HAVING` counts groups, not rows:

```python
# SQL: counts how many IDs are duplicated (e.g., 10 IDs appear more than once)
SELECT COUNT(*) FROM (
    SELECT id FROM data GROUP BY id HAVING COUNT(*) > 1
)

# Polars: counts all rows with duplicate IDs (e.g., 47 rows total)
df.filter(pl.col("id").is_duplicated()).height

# To match, SQL needs to count rows:
SELECT COUNT(*) FROM data WHERE id IN (
    SELECT id FROM data GROUP BY id HAVING COUNT(*) > 1
)
```

---

## Stretch Goals (Ungraded)

1. **Pattern validation**: Check that order IDs match the pattern `ORD-\d{10}`
2. **Date range validation**: Check that all dates are within the expected business period
3. **Referential integrity**: Verify that all customer_ids reference existing customers
4. **Export formats**: Generate the report as both JSON and Markdown
5. **Visualization**: Create a simple ASCII histogram of the `total` column distribution
