# G0 — Data Detective

| Level | Type | Time | Prereqs | Competencies |
|-------|------|------|---------|--------------|
| L0 Gate | Build | 2–3 hours | 0.1–0.6 | C02 (Apply), C03 (Aware) |

---

## Learning Objectives

By completing this gate, you demonstrate that you can:

1. **Profile** a messy dataset to discover hidden issues
2. **Apply** Python file handling, Polars, and SQL together
3. **Identify** statistical anomalies and data quality problems
4. **Document** findings clearly for stakeholders

---

## The Problem

The Northpeak Outfitters data team received an urgent request: the finance team exported a "quick snapshot" of orders, products, and customers into a single file for an executive presentation. The export was done hastily, and now the VP of Data is concerned it may contain errors that could embarrass the company.

Your job is to **profile this export and document every issue you find** before it goes to the board.

This is a real scenario. In production, messy exports cause:

- **Incorrect dashboards**: A financial services company reported $2M in phantom revenue because duplicate orders weren't caught
- **Failed integrations**: A retail chain's inventory sync broke when encoding issues corrupted product names
- **Wrong decisions**: A startup pivoted strategy based on "user growth" that was actually duplicate accounts

---

## The Concept

**Data profiling** is the systematic examination of data to understand its structure, content, and quality. Before you can clean data, you must know what's wrong with it.

A good data profile answers:

1. **Structure**: What columns exist? What are their types?
2. **Completeness**: How many nulls? Which fields are sparse?
3. **Uniqueness**: Are IDs actually unique? Are there duplicates?
4. **Validity**: Do values follow expected patterns? Are there outliers?
5. **Consistency**: Do related fields match? Are encodings correct?

```mermaid
flowchart LR
    subgraph Input
        RAW[Messy Export]
    end

    subgraph Profiling
        STRUCT[Structure Analysis]
        COMPLETE[Completeness Check]
        UNIQUE[Uniqueness Check]
        VALID[Validity Check]
        CONSIST[Consistency Check]
    end

    subgraph Output
        REPORT[Findings Report]
    end

    RAW --> STRUCT --> COMPLETE --> UNIQUE --> VALID --> CONSIST --> REPORT
```

### The Data Detective Process

Think of data profiling like a detective investigation:

1. **Survey the scene**: Load the data, check shape and types
2. **Look for obvious clues**: Nulls, duplicates, obviously wrong values
3. **Dig deeper**: Statistical outliers, encoding issues, business rule violations
4. **Document everything**: Each finding with evidence and severity
5. **Summarize for the jury**: Executive summary of what's wrong

---

## Build It

### Step 1: Profile Structure

First, understand what you're working with:

```python
def profile_structure(df: pl.DataFrame) -> dict:
    """Analyze the structure of a DataFrame.

    Returns:
        Dictionary with:
        - row_count: Number of rows
        - column_count: Number of columns
        - columns: Dict mapping column name to dtype
        - memory_bytes: Approximate memory usage
    """
    return {
        "row_count": df.height,
        "column_count": df.width,
        "columns": {col: str(df[col].dtype) for col in df.columns},
        "memory_bytes": df.estimated_size(),
    }
```

### Step 2: Check Completeness

Find columns with missing data:

```python
def profile_completeness(df: pl.DataFrame) -> dict[str, float]:
    """Calculate null rate for each column.

    Returns:
        Dictionary mapping column name to null percentage (0-100).
    """
    null_rates = {}
    for col in df.columns:
        null_count = df[col].null_count()
        null_rates[col] = (null_count / df.height) * 100
    return null_rates
```

### Step 3: Check Uniqueness

Identify duplicate IDs and near-duplicates:

```python
def find_duplicates(df: pl.DataFrame, id_col: str) -> pl.DataFrame:
    """Find rows with duplicate ID values.

    Returns:
        DataFrame of duplicate rows.
    """
    return df.filter(pl.col(id_col).is_duplicated())
```

### Step 4: Validate Values

Check for business rule violations:

```python
def find_violations(df: pl.DataFrame) -> list[dict]:
    """Find rows violating business rules.

    Rules checked:
    - Prices must be positive
    - Discounts must be <= 40%
    - Delivery dates must be after order dates

    Returns:
        List of violation records with rule, count, and examples.
    """
    violations = []

    # Check negative prices
    if "price" in df.columns:
        bad_prices = df.filter(pl.col("price") < 0)
        if bad_prices.height > 0:
            violations.append(
                {
                    "rule": "positive_price",
                    "count": bad_prices.height,
                    "examples": bad_prices.head(3).to_dicts(),
                }
            )

    return violations
```

### Step 5: Detect Anomalies

Use statistics to find outliers:

```python
def find_statistical_outliers(df: pl.DataFrame, col: str, threshold: float = 3.0) -> pl.DataFrame:
    """Find rows where column value is > threshold std devs from mean."""
    mean = df[col].mean()
    std = df[col].std()

    return df.filter(((pl.col(col) - mean).abs() / std) > threshold)
```

### Step 6: Verify with SQL

Always cross-check findings with a second method:

```python
import duckdb


def verify_with_sql(df: pl.DataFrame, finding: str) -> bool:
    """Verify a Polars finding using SQL.

    Example: Verify duplicate count matches between Polars and SQL.
    """
    conn = duckdb.connect()
    conn.register("data", df.to_arrow())

    if finding == "duplicate_ids":
        polars_count = df.filter(pl.col("id").is_duplicated()).height
        sql_result = conn.execute("""
            SELECT COUNT(*) FROM (
                SELECT id FROM data
                GROUP BY id HAVING COUNT(*) > 1
            )
        """).fetchone()[0]
        # Note: SQL counts unique duplicate IDs, Polars counts all duplicate rows
        return polars_count > 0 and sql_result > 0

    return False
```

---

## Use It

Run your profiler on the messy export:

```bash
# Generate the messy export
python -m datasets.generators.cli generate --output data/exports --defects --defect-rate 0.1

# Run your profiler
python modules/L0/G0_data_detective/lab/profiler.py data/exports/messy_export.parquet

# Expected output:
#
# === Data Detective Report ===
#
# Structure:
#   Rows: 5,000
#   Columns: 15
#
# Completeness Issues:
#   - customer_email: 2.3% null
#   - delivery_date: 15.1% null
#
# Duplicate Issues:
#   - 47 rows have duplicate order IDs
#   - 12 rows have duplicate customer IDs
#
# Validation Failures:
#   - 23 orders with negative prices
#   - 8 orders with discount > 40%
#   - 15 orders with delivery before order
#
# Statistical Outliers:
#   - 5 orders with total > 3 std devs from mean
#
# Overall Health: POOR (67/100)
# Recommendation: DO NOT USE for executive presentation
```

---

## Failure Modes & Debugging

### "No duplicates found" but there are duplicates

**Symptom**: Your duplicate check returns empty even though you can see duplicates manually.

**Cause**: Column type mismatch. If IDs were read as strings with trailing spaces, `"ORD-001"` != `"ORD-001 "`.

**Fix**: Strip whitespace before comparing:

```python
df = df.with_columns(pl.col("id").str.strip_chars())
```

**Foundation broken**: F2 (Data Quality) — garbage in, garbage out.

### "Encoding looks fine" but downstream systems fail

**Symptom**: Your profiler doesn't flag encoding issues, but the data breaks when exported to CSV.

**Cause**: Invalid UTF-8 bytes that display as replacement characters in your terminal but cause errors elsewhere.

**Fix**: Check for replacement characters explicitly:

```python
def has_encoding_issues(text: str) -> bool:
    return "\ufffd" in text or any(ord(c) > 127 and ord(c) < 160 for c in text)
```

**Foundation broken**: F2 (Data Quality) — hidden defects.

### "Statistical test says no outliers" but the data looks wrong

**Symptom**: Z-score analysis finds nothing, but eyeballing the histogram shows obvious problems.

**Cause**: Heavy-tailed distributions make z-scores unreliable. A few extreme outliers inflate the standard deviation.

**Fix**: Use robust statistics (IQR method) instead:

```python
def find_outliers_iqr(df: pl.DataFrame, col: str) -> pl.DataFrame:
    q1 = df[col].quantile(0.25)
    q3 = df[col].quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr
    return df.filter((pl.col(col) < lower) | (pl.col(col) > upper))
```

**Foundation broken**: F7 (Agent Observability) — wrong metrics lead to wrong conclusions.

---

## Going Deeper

### Automated Data Quality Tools

In production, teams use dedicated profiling tools:

- **Great Expectations**: Define and test data expectations declaratively
- **pandas-profiling / ydata-profiling**: One-line profile reports
- **dbt tests**: Data tests embedded in transformation pipelines
- **Monte Carlo, Anomalo**: Commercial data observability platforms

These tools automate what you're doing manually in this gate. Understanding the fundamentals helps you configure them correctly.

### Schema Registries

For ongoing data quality, teams use **schema registries** that:

- Store expected schemas with versions
- Validate incoming data against schemas
- Alert when schemas drift unexpectedly

This is covered in Module 1.4 (Data Quality & Contracts).

---

## Lab

Your task is to implement a complete data profiler and generate a findings report for a messy Northpeak export.

**See [LAB.md](LAB.md) for detailed instructions.**

```bash
# Run the lab tests
make lab M=G0

# Check your grade
make grade M=G0

# Get hints if stuck
make hint M=G0 N=1
```

---

## Key Terms

| Term | What people say | Precise definition |
|------|-----------------|-------------------|
| Data profiling | "Checking the data" | Systematic analysis of data structure, content, and quality |
| Null rate | "Missing data percentage" | Count of null values / total rows × 100 |
| Cardinality | "Number of unique values" | Count of distinct values in a column |
| Outlier | "Weird value" | Data point significantly distant from other observations |
| Business rule | "Data constraint" | Logical constraint that valid data must satisfy |

---

## Further Reading

- [Data Quality Fundamentals](https://www.oreilly.com/library/view/data-quality-fundamentals/9781098112035/) — O'Reilly book on data quality principles
- [Great Expectations Documentation](https://docs.greatexpectations.io/) — Popular data validation framework
- [Polars Expressions Guide](https://pola-rs.github.io/polars/user-guide/expressions/) — Deep dive into Polars filtering and aggregation
