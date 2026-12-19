# 0.3 — Tabular Data with Polars & DuckDB

**Level:** L0 Onboarding | **Type:** Build | **Time:** 4–5 hours | **Prereqs:** 0.2 Python for Data Engineering
**Competencies:** DataFrame operations, SQL querying, data formats | **Foundations:** F3 (Semantic Clarity)

---

## Learning Objectives

By the end of this module you will be able to:

1. Load, filter, group, and join tabular data using Polars DataFrames
2. Write equivalent SQL queries in DuckDB and verify results match
3. Choose between CSV, Parquet, and JSONL formats based on use case
4. Use lazy evaluation to process data larger than memory
5. Identify semantic ambiguity in business metrics like "revenue" and "active customer"

---

## The Problem

Your third week at Northpeak Outfitters. The VP of Sales stops by your desk with an urgent request: "The board meeting is tomorrow. I need total revenue by region, year-over-year growth, and our top 10 customers by order value. The finance team says revenue is €4.2M, but marketing says €3.8M. Can you figure out what's going on?"

You pull the order data into a spreadsheet. After five minutes of scrolling through 100,000 rows, Excel freezes. You restart and try filtering in another tab. Twenty minutes later, you have a number—€3.95M. Neither team's figure.

The next morning, the VP calls. "The board asked about returns. What's our net revenue after refunds?" You realize you forgot to subtract cancelled orders. And returned orders. And orders that are still pending. What exactly *is* revenue, anyway?

This is the semantic clarity problem—Foundation F3 of agent-ready data. If two teams can look at the same data and calculate "revenue" differently, imagine what happens when an AI agent tries to answer "What was our Q4 revenue?" It will confidently produce a number. The number might be defensible. But it won't be what the board expects.

A 2023 survey by Monte Carlo found that **68% of data teams report conflicting metric definitions** as a top data quality issue. The cost isn't just wrong reports—it's lost trust. Once executives learn that "the data can't be trusted," every future insight gets questioned.

---

## The Concept

Tabular data—rows and columns—is the foundation of business analytics. Before we build AI pipelines, we need to master two modern tools for tabular data: **Polars** (Python DataFrame library) and **DuckDB** (embedded SQL database).

### Why Two Tools?

You might wonder why we learn both. Here's why:

| Scenario | Better Tool | Why |
|----------|-------------|-----|
| Exploratory analysis | Polars | Fluent chained operations, great autocomplete |
| Complex joins, window functions | DuckDB | SQL is designed for this |
| Data pipeline transforms | Either | Pick what your team knows |
| Ad-hoc business queries | DuckDB | Stakeholders can read SQL |
| Validating AI-generated SQL | Both | Run queries in Polars to verify |

The key insight: **run the same analysis in both and compare results**. This catches semantic ambiguity (did we filter correctly?), implementation bugs (off-by-one errors), and AI hallucinations (wrong column names).

### Polars: Modern DataFrames

Polars is a DataFrame library written in Rust. It's faster than pandas and has cleaner syntax:

```python
import polars as pl

# Load orders
orders = pl.read_parquet("orders.parquet")

# Revenue by region (eager evaluation)
revenue_by_region = (
    orders
    .filter(pl.col("status") == "delivered")  # Only completed orders
    .group_by("region")
    .agg(pl.col("total").sum().alias("revenue"))
    .sort("revenue", descending=True)
)
```

Key Polars concepts:

- **Expressions**: `pl.col("total")`, `pl.lit(100)`, `pl.col("a") + pl.col("b")`
- **Lazy vs Eager**: `.lazy()` builds a query plan; `.collect()` executes it
- **Method chaining**: Each operation returns a new DataFrame

### DuckDB: SQL Everywhere

DuckDB is an in-process SQL database. No server needed—it runs inside your Python process:

```python
import duckdb

conn = duckdb.connect()

# Load Parquet directly with SQL
result = conn.execute("""
    SELECT region, SUM(total) as revenue
    FROM read_parquet('orders.parquet')
    WHERE status = 'delivered'
    GROUP BY region
    ORDER BY revenue DESC
""").fetchdf()
```

DuckDB can also query Polars DataFrames directly:

```python
# Register Polars DataFrame
conn.register("orders", orders.to_arrow())

# Query with SQL
result = conn.execute("SELECT COUNT(*) FROM orders").fetchone()
```

### File Formats: Choose Wisely

| Format | Compression | Schema | Best For |
|--------|-------------|--------|----------|
| CSV | None | No | Small files, human editing, legacy systems |
| Parquet | Excellent | Yes | Analytics, large datasets, columnar queries |
| JSONL | Minimal | Flexible | Event streams, nested data, schema evolution |

**Parquet** is the default choice for data engineering. It's columnar (fast aggregations), compressed (10x smaller than CSV), and schema-aware (types are preserved).

```python
# CSV: loses types, slow for large files
orders = pl.read_csv("orders.csv")  # price might become String!

# Parquet: fast, typed, compressed
orders = pl.read_parquet("orders.parquet")  # price is Float64
```

### Lazy Evaluation: Process Larger-Than-Memory Data

What if your data doesn't fit in RAM? Polars' lazy mode builds a query plan without loading data:

```python
# Lazy: build query plan
query = (
    pl.scan_parquet("orders/*.parquet")  # Glob pattern for partitioned data
    .filter(pl.col("year") == 2024)
    .group_by("region")
    .agg(pl.col("total").sum())
)

# Execute: Polars optimizes and streams
result = query.collect()  # Only now does processing happen
```

```mermaid
flowchart LR
    subgraph Eager["Eager Execution"]
        E1[Read 10GB] --> E2[Filter] --> E3[Group] --> E4[Result]
        note1["All 10GB in memory"]
    end

    subgraph Lazy["Lazy Execution"]
        L1[Scan] --> L2[Push filter down] --> L3[Read only needed columns] --> L4[Stream & aggregate]
        note2["Constant memory"]
    end

    style note1 fill:#ffcccc
    style note2 fill:#ccffcc
```

### SQL Essentials for Data Engineering

If you're new to SQL, here are the patterns you'll use daily:

**SELECT, WHERE, ORDER BY** — Basic filtering:
```sql
SELECT customer_id, total, status
FROM orders
WHERE status = 'delivered' AND total > 100
ORDER BY total DESC
LIMIT 10;
```

**GROUP BY** — Aggregation:
```sql
SELECT region, COUNT(*) as order_count, SUM(total) as revenue
FROM orders
GROUP BY region
HAVING SUM(total) > 10000;
```

**JOIN** — Combining tables:
```sql
SELECT o.id, c.name, o.total
FROM orders o
INNER JOIN customers c ON o.customer_id = c.id;
```

**Window Functions** — Analytics within groups:
```sql
SELECT
    customer_id,
    total,
    SUM(total) OVER (PARTITION BY customer_id ORDER BY created_at) as running_total,
    ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY total DESC) as rank
FROM orders;
```

### The Semantic Clarity Challenge

Now, back to our problem: what is "revenue"?

Here are five plausible definitions:

1. `SUM(total)` — All order totals
2. `SUM(total) WHERE status = 'delivered'` — Only delivered orders
3. `SUM(total) WHERE status IN ('delivered', 'shipped')` — Fulfilled orders
4. `SUM(total) - SUM(refund_amount)` — Net of refunds
5. `SUM(total * (1 - discount))` — After discounts

Each definition is reasonable. Each gives a different number. Without agreement on the definition, every report is questionable.

This is why module 3.7 introduces **semantic layers**—a single source of truth for metric definitions. For now, our solution is simpler: **document every assumption, run queries both ways, and flag when results differ**.

---

## Build It

Let's build a query runner that answers business questions in both Polars and SQL, then compares results.

### Step 1: Set Up the Data

First, we'll create sample data that mimics Northpeak's order system:

```python
# datasets/generators/queries_lab.py
from datasets.generators.entities import OrderGenerator, CustomerGenerator, ProductGenerator, StoreGenerator
from datasets.generators.config import GeneratorConfig
import polars as pl
from pathlib import Path

def generate_lab_data(output_dir: Path, seed: int = 42) -> None:
    """Generate sample data for the 0.3 lab."""
    output_dir.mkdir(parents=True, exist_ok=True)
    config = GeneratorConfig(seed=seed, scale="small", inject_defects=False)

    # Generate entities
    products = list(ProductGenerator(config).generate())
    customers = list(CustomerGenerator(config).generate())
    stores = list(StoreGenerator(config).generate())

    # Generate orders
    order_gen = OrderGenerator(
        config,
        customer_ids=[c["id"] for c in customers],
        product_ids=[p["id"] for p in products],
        store_ids=[s["id"] for s in stores],
    )
    orders = list(order_gen.generate())

    # Save as Parquet
    pl.DataFrame(products).write_parquet(output_dir / "products.parquet")
    pl.DataFrame(customers).write_parquet(output_dir / "customers.parquet")
    pl.DataFrame(stores).write_parquet(output_dir / "stores.parquet")

    # Flatten orders (expand items into separate rows for order_items)
    order_rows = []
    item_rows = []
    for order in orders:
        order_rows.append({
            "id": order["id"],
            "customer_id": order["customer_id"],
            "store_id": order["store_id"],
            "total": order["total"],
            "status": order["status"],
            "created_at": order["created_at"],
        })
        for item in order["items"]:
            item_rows.append({
                "order_id": order["id"],
                **item
            })

    pl.DataFrame(order_rows).write_parquet(output_dir / "orders.parquet")
    pl.DataFrame(item_rows).write_parquet(output_dir / "order_items.parquet")
```

### Step 2: Create the Query Runner

```python
# aide/data/frames.py (already exists, we're using it)
from aide.data import polars_to_duckdb, duckdb_to_polars, compare_results
import polars as pl
import duckdb

def run_and_compare(
    polars_query: callable,
    sql_query: str,
    tables: dict[str, pl.DataFrame],
    sort_by: list[str] | None = None,
) -> dict:
    """Run a query in both Polars and SQL, compare results.

    Args:
        polars_query: Function that takes tables dict and returns DataFrame
        sql_query: SQL query string
        tables: Dict mapping table names to DataFrames
        sort_by: Columns to sort by before comparing

    Returns:
        Comparison result dict with 'match' key
    """
    # Run Polars query
    polars_result = polars_query(tables)

    # Run SQL query
    conn = duckdb.connect()
    for name, df in tables.items():
        polars_to_duckdb(df, conn, name)
    sql_result = duckdb_to_polars(conn, sql_query)

    # Compare
    return compare_results(polars_result, sql_result, sort_by=sort_by)
```

### Step 3: Answer Business Questions

Here's how we answer "Total revenue by region":

```python
import polars as pl
import duckdb

# Load data
orders = pl.read_parquet("data/orders.parquet")
stores = pl.read_parquet("data/stores.parquet")

# POLARS: Revenue by region (only delivered orders)
polars_result = (
    orders
    .filter(pl.col("status") == "delivered")
    .join(stores, left_on="store_id", right_on="id")
    .group_by("region")
    .agg(pl.col("total").sum().alias("revenue"))
    .sort("region")
)

# SQL: Same query
conn = duckdb.connect()
sql_result = conn.execute("""
    SELECT s.region, SUM(o.total) as revenue
    FROM read_parquet('data/orders.parquet') o
    JOIN read_parquet('data/stores.parquet') s ON o.store_id = s.id
    WHERE o.status = 'delivered'
    GROUP BY s.region
    ORDER BY s.region
""").pl()

# Compare
from aide.data import compare_results
result = compare_results(polars_result, sql_result)
print(f"Results match: {result['match']}")  # True
```

### Step 4: Handle Lazy Evaluation

For large datasets, use lazy mode:

```python
# Lazy query - doesn't execute until .collect()
lazy_result = (
    pl.scan_parquet("data/orders.parquet")
    .filter(pl.col("status") == "delivered")
    .group_by("store_id")
    .agg(pl.col("total").sum().alias("revenue"))
    .sort("revenue", descending=True)
    .head(10)
)

# View the query plan
print(lazy_result.explain())

# Execute
result = lazy_result.collect()
```

---

## Use It

Let's answer Northpeak's business questions.

```bash
# Generate sample data
python -c "
from pathlib import Path
import polars as pl

# Create sample orders
orders = pl.DataFrame({
    'id': ['ORD-001', 'ORD-002', 'ORD-003', 'ORD-004', 'ORD-005'],
    'customer_id': ['CUST-001', 'CUST-001', 'CUST-002', 'CUST-003', 'CUST-002'],
    'store_id': ['STORE-001', 'STORE-002', 'STORE-001', 'STORE-002', 'STORE-001'],
    'total': [150.0, 275.0, 89.0, 420.0, 55.0],
    'status': ['delivered', 'delivered', 'cancelled', 'shipped', 'delivered'],
    'created_at': ['2024-01-15', '2024-01-16', '2024-01-17', '2024-01-18', '2024-01-19'],
})

stores = pl.DataFrame({
    'id': ['STORE-001', 'STORE-002'],
    'region': ['EU', 'US'],
})

Path('data').mkdir(exist_ok=True)
orders.write_parquet('data/orders.parquet')
stores.write_parquet('data/stores.parquet')
print('Sample data created')
"
```

Now run queries:

```python
import polars as pl
import duckdb

# Load data
orders = pl.read_parquet("data/orders.parquet")
stores = pl.read_parquet("data/stores.parquet")

# Question: What's our revenue by region (delivered orders only)?
result = (
    orders
    .filter(pl.col("status") == "delivered")
    .join(stores, left_on="store_id", right_on="id")
    .group_by("region")
    .agg(pl.col("total").sum().alias("revenue"))
)
print(result)
```

Expected output:

```
shape: (2, 2)
┌────────┬─────────┐
│ region ┆ revenue │
│ ---    ┆ ---     │
│ str    ┆ f64     │
╞════════╪═════════╡
│ EU     ┆ 205.0   │
│ US     ┆ 275.0   │
└────────┴─────────┘
```

---

## Ship It

This module adds `aide/data/` to the toolkit:

```
aide/
├── data/
│   ├── __init__.py
│   └── frames.py     # polars_to_duckdb, duckdb_to_polars, compare_results
├── io/               # From 0.2
└── ...
```

**What we built:**
- `polars_to_duckdb()`: Register Polars DataFrame in DuckDB
- `duckdb_to_polars()`: Execute SQL and return Polars DataFrame
- `compare_results()`: Verify Polars and SQL produce same results
- `schema_to_dict()`: Export schema for validation

**Used by later modules:**
- Module 1.1 (Data Management) adds `DatasetManifest` for dataset metadata
- Module 2.1 (Features) adds `LeakageFreeSplitter` for train/test splits
- Module 3.7 (Text-to-SQL) uses comparison to validate AI-generated SQL

---

## Failure Modes & Debugging

### "Results differ between Polars and SQL"

**Symptom:** `compare_results()` returns `match: False`.

**Cause:** Different interpretations of the query. Common issues:
- Null handling differs (`NULL != NULL` in SQL but `null == null` in Polars)
- Floating-point precision differences
- Different sort orders

**Fix:** Always specify null handling and sort order explicitly:
```python
# Polars
df.filter(pl.col("x").is_not_null())

# SQL
WHERE x IS NOT NULL
```

**Foundation broken:** F3 (Semantic Clarity) — If tools disagree, definitions are ambiguous.

### "Lazy query uses too much memory"

**Symptom:** Memory spikes when running `.collect()`.

**Cause:** Query plan doesn't push filters down, or intermediate results are large.

**Fix:** Check the query plan with `.explain()`. Ensure filters come before joins:
```python
# BAD: filter after join (joins entire table)
result = df1.join(df2, on="id").filter(pl.col("status") == "active")

# GOOD: filter before join (reduces data early)
result = df1.filter(pl.col("status") == "active").join(df2, on="id")
```

**Foundation broken:** F5 (Auditability) — Can't audit data we can't process.

### "Column 'X' not found"

**Symptom:** `ColumnNotFoundError` or SQL error.

**Cause:** Typo in column name, or column was renamed in a previous step.

**Fix:** Print the schema before each operation:
```python
print(df.schema)  # Polars
print(conn.execute("DESCRIBE my_table").fetchall())  # DuckDB
```

**Foundation broken:** F2 (Data Quality) — Schema issues cause silent failures.

### "Metric doesn't match stakeholder's number"

**Symptom:** Your calculated revenue differs from finance's report.

**Cause:** Different definitions of "revenue" (see The Concept section).

**Fix:** Document your definition and ask stakeholders to confirm:
```python
# DEFINITION: Revenue = SUM(total) for orders with status = 'delivered'
# Excludes: cancelled, pending, returned orders
# Includes: shipped orders (assumed delivered)
revenue = orders.filter(pl.col("status") == "delivered")["total"].sum()
```

**Foundation broken:** F3 (Semantic Clarity) — Ambiguous metrics poison AI answers.

---

## Going Deeper

### Polars Expressions Are Composable

Polars expressions can be combined into reusable building blocks:

```python
# Define reusable expressions
is_high_value = pl.col("total") > 500
is_delivered = pl.col("status") == "delivered"
net_total = pl.col("total") - pl.col("refund").fill_null(0)

# Use in queries
high_value_orders = orders.filter(is_high_value & is_delivered)
net_revenue = orders.select(net_total.sum())
```

### DuckDB's Query Optimizer

DuckDB optimizes queries automatically. These are equivalent:

```sql
-- Written naively
SELECT * FROM (SELECT * FROM orders WHERE status = 'delivered') o
JOIN stores s ON o.store_id = s.id
WHERE s.region = 'EU';

-- Optimized internally to push filters down
SELECT * FROM orders o
JOIN stores s ON o.store_id = s.id
WHERE o.status = 'delivered' AND s.region = 'EU';
```

Use `EXPLAIN ANALYZE` to see the actual execution plan:

```sql
EXPLAIN ANALYZE
SELECT region, SUM(total) FROM orders o
JOIN stores s ON o.store_id = s.id
GROUP BY region;
```

### Partitioned Parquet for Large Datasets

For datasets with millions of rows, partition by date or region:

```python
# Write partitioned data
orders.write_parquet(
    "orders/",
    partition_by=["year", "month"],
)

# Read efficiently (only relevant partitions)
jan_2024 = pl.scan_parquet("orders/year=2024/month=1/*.parquet").collect()
```

---

## Lab

See [LAB.md](./LAB.md) for the hands-on exercise.

**Commands:**
- `make lab M=0.3` — Run lab tests
- `make grade M=0.3` — Grade your solution
- `make hint M=0.3 N=1` — Get a hint (tier 1-3)
- `make checkpoint M=0.3` — Install reference code

---

## Exercises

See [exercises.md](./exercises.md) for additional practice.

---

## Check Yourself

See [quiz.md](./quiz.md) for self-assessment questions.

---

## Key Terms

| Term | What people say | Precise definition |
|------|-----------------|-------------------|
| **DataFrame** | "Table", "spreadsheet" | An in-memory tabular data structure with named columns and typed values. |
| **Lazy evaluation** | "Deferred execution", "query plan" | Building a computation graph without executing it, allowing for optimization before execution. |
| **Parquet** | "Columnar format", "efficient storage" | A binary columnar storage format that supports compression and schema preservation. |
| **Window function** | "Analytics function", "OVER clause" | SQL function that computes a value based on a group of rows related to the current row. |
| **Semantic clarity** | "Agreed definitions", "single source of truth" | The state where all stakeholders agree on what a metric or term means. Foundation F3. |

---

## Further Reading

1. [Polars User Guide](https://docs.pola.rs/) — Official documentation with examples
2. [DuckDB Documentation](https://duckdb.org/docs/) — SQL reference and integration guides
3. [Apache Parquet Format](https://parquet.apache.org/docs/) — Specification for the columnar format
4. [Mode SQL Tutorial](https://mode.com/sql-tutorial/) — Comprehensive SQL learning resource
5. [The Metric Layer Problem](https://atlan.com/metric-layer/) — Why semantic layers matter
