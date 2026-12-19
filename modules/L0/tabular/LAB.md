# Lab 0.3 — Business Questions in Polars and SQL

## Context

Northpeak Outfitters needs answers to 10 critical business questions for the quarterly board meeting. The VP of Sales has asked you to provide answers that can be verified—meaning you'll implement each query in both Polars and SQL, and confirm the results match.

You'll work with these tables:

- **orders**: Order records with id, customer_id, store_id, total, status, created_at
- **customers**: Customer data with id, name, email, region, tier
- **stores**: Store information with id, name, region, type
- **order_items**: Line items with order_id, product_id, quantity, unit_price, discount

Your task is to implement 10 query functions that answer specific business questions. Each function must implement both Polars and SQL versions that produce identical results.

---

## Tasks

### Task 1: Total Revenue by Region

Implement `query_revenue_by_region()` that returns total revenue (sum of order totals) grouped by store region. Only include orders with status "delivered".

**Test:** `test_revenue_by_region`

### Task 2: Top 10 Customers by Order Value

Implement `query_top_customers()` that returns the top 10 customers by total order value, with their name and total spent.

**Test:** `test_top_customers`

### Task 3: Order Count by Status

Implement `query_order_counts()` that returns the count of orders grouped by status.

**Test:** `test_order_counts`

### Task 4: Average Order Value by Customer Tier

Implement `query_avg_by_tier()` that returns the average order total grouped by customer tier.

**Test:** `test_avg_by_tier`

### Task 5: Monthly Revenue Trend

Implement `query_monthly_revenue()` that returns total revenue by year-month, sorted chronologically.

**Test:** `test_monthly_revenue`

### Task 6: Customers with No Orders

Implement `query_customers_no_orders()` that returns customers who have never placed an order.

**Test:** `test_customers_no_orders`

### Task 7: High-Discount Orders

Implement `query_high_discount_orders()` that finds orders containing any item with a discount greater than 20% (0.2). Return order_id and max discount.

**Test:** `test_high_discount_orders`

### Task 8: Running Total by Customer

Implement `query_running_total()` that calculates a running total of order amounts per customer, ordered by date. This requires a window function.

**Test:** `test_running_total`

### Task 9: Store Performance Ranking

Implement `query_store_ranking()` that ranks stores by total revenue within their region.

**Test:** `test_store_ranking`

### Task 10: Results Match Verification

Implement the `verify_all_queries()` function that runs all 9 queries above in both Polars and SQL, and returns True only if all results match.

**Test:** `test_all_queries_match`

---

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Revenue by region returns correct totals | `test_revenue_by_region` | 10 |
| Top 10 customers correctly identified | `test_top_customers` | 10 |
| Order counts by status are accurate | `test_order_counts` | 10 |
| Average by tier calculation correct | `test_avg_by_tier` | 10 |
| Monthly trend correctly parsed and sorted | `test_monthly_revenue` | 10 |
| Left join finds customers without orders | `test_customers_no_orders` | 10 |
| High-discount filter with aggregation works | `test_high_discount_orders` | 10 |
| Window function for running total correct | `test_running_total` | 10 |
| Ranking window function correct | `test_store_ranking` | 10 |
| All Polars and SQL results match | `test_all_queries_match` | 10 |

**Total: 100 points**

---

## How to Run

```bash
# Run all lab tests
make lab M=0.3

# Run specific test
pytest modules/L0/tabular/lab/tests/test_queries.py::test_revenue_by_region -v

# Check your grade
make grade M=0.3

# Get hints (1=nudge, 2=approach, 3=near-solution)
make hint M=0.3 N=1
```

---

## Starter Code

The starter code is in `modules/L0/tabular/lab/queries.py`. Each function has a docstring explaining the expected input and output.

```python
# Example function signature
def query_revenue_by_region_polars(orders: pl.DataFrame, stores: pl.DataFrame) -> pl.DataFrame:
    """Calculate total revenue by region for delivered orders.

    Args:
        orders: DataFrame with columns [id, store_id, total, status, ...]
        stores: DataFrame with columns [id, region, ...]

    Returns:
        DataFrame with columns [region, revenue] sorted by region.
    """
    # TODO: Implement this function
    # Test: test_revenue_by_region
    raise NotImplementedError("Implement query_revenue_by_region_polars")
```

---

## Common Errors

### "ColumnNotFoundError: 'region'"

You're trying to access a column that doesn't exist. The `region` column is in `stores`, not `orders`. You need to join the tables first:

```python
# Wrong
orders.group_by("region")

# Right
orders.join(stores, left_on="store_id", right_on="id").group_by("region")
```

### "SchemaError: cannot perform operation on two different string types"

Polars distinguishes between `String` (variable length) and `Categorical` types. When comparing columns from different DataFrames, cast to the same type:

```python
# If needed
df = df.with_columns(pl.col("status").cast(pl.String))
```

### "AssertionError: Results don't match"

Your Polars and SQL results have different values. Common causes:

1. **Different null handling**: SQL treats `NULL != NULL` as unknown, Polars may handle it differently
2. **Sort order**: Make sure both results are sorted the same way
3. **Floating-point precision**: Use `compare_results()` with a tolerance

```python
# Always sort before comparing
polars_result = polars_result.sort("region")
sql_result = sql_result.sort("region")
```

### "Invalid month format"

For monthly revenue, you need to extract year and month from the timestamp:

```python
# Polars
df.with_columns(
    pl.col("created_at").str.slice(0, 7).alias("year_month")
)

# SQL
strftime('%Y-%m', created_at) as year_month
```

### "Window function not working"

Window functions require `over()` in Polars and `OVER()` in SQL:

```python
# Polars - running total
df.with_columns(
    pl.col("total").cum_sum().over("customer_id").alias("running_total")
)

# SQL - running total
SUM(total) OVER (
    PARTITION BY customer_id
    ORDER BY created_at
    ROWS UNBOUNDED PRECEDING
) as running_total
```

---

## Stretch Goals (Ungraded)

1. **Year-over-year growth**: Calculate YoY growth percentage by region
2. **Cohort analysis**: Group customers by their first order month
3. **RFM scoring**: Calculate Recency, Frequency, Monetary value for each customer
4. **Lazy optimization**: Rewrite queries using `pl.scan_parquet()` and check memory usage
