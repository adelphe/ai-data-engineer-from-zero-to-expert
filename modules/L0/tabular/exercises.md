# Exercises — 0.3 Tabular Data with Polars & DuckDB

## Exercise 1: Format Conversion (Easy)

Convert the following CSV data to Parquet and back, verifying the data is identical:

```python
import polars as pl
from pathlib import Path

# Given this CSV string
csv_data = """id,name,price,in_stock
P001,Widget,29.99,true
P002,Gadget,49.99,false
P003,Gizmo,19.99,true
"""

# Task 1: Write to a temporary CSV file
# Task 2: Read CSV and write to Parquet
# Task 3: Read Parquet and verify schema (types should be preserved)
# Task 4: Compare row counts
```

**Expected outcome:** The Parquet file should have correct types: Int64/String for id, String for name, Float64 for price, Boolean for in_stock.

---

## Exercise 2: Multi-Table Join (Medium)

Given three tables (orders, customers, products), write a query that shows:
- Customer name
- Product name
- Order total
- Order date

For the top 5 largest orders.

```python
# Sample data
orders = pl.DataFrame({
    "id": ["O1", "O2", "O3", "O4", "O5", "O6"],
    "customer_id": ["C1", "C2", "C1", "C3", "C2", "C1"],
    "product_id": ["P1", "P2", "P3", "P1", "P3", "P2"],
    "total": [100, 250, 75, 300, 180, 420],
    "order_date": ["2024-01-01", "2024-01-02", "2024-01-03",
                   "2024-01-04", "2024-01-05", "2024-01-06"],
})

customers = pl.DataFrame({
    "id": ["C1", "C2", "C3"],
    "name": ["Alice", "Bob", "Carol"],
})

products = pl.DataFrame({
    "id": ["P1", "P2", "P3"],
    "name": ["Widget", "Gadget", "Gizmo"],
})

# Your query here
```

Write the query in both Polars and SQL, then verify results match.

---

## Exercise 3: Window Functions Deep Dive (Medium-Hard)

Using the sample orders data, calculate for each order:
1. The order's rank within its customer's orders (by total, descending)
2. The percentage of the customer's total spending this order represents
3. The difference from the customer's average order value

```python
orders = pl.DataFrame({
    "id": ["O1", "O2", "O3", "O4", "O5"],
    "customer_id": ["C1", "C1", "C1", "C2", "C2"],
    "total": [100, 250, 75, 300, 200],
})

# Expected output columns:
# id, customer_id, total, rank, pct_of_total, diff_from_avg
```

**Hints:**
- Use `.over("customer_id")` for partitioning in Polars
- For percentage: order_total / sum(total).over(customer_id)
- For diff from avg: total - mean(total).over(customer_id)

---

## Exercise 4: Semantic Clarity Investigation (Hard)

The marketing and finance teams at Northpeak report different "active customer" counts:
- Marketing says: 1,247 active customers
- Finance says: 892 active customers

Both teams used the same orders table. Investigate the discrepancy by implementing both definitions:

```python
# Marketing's definition: Customers with ANY order in the last 90 days
def marketing_active_customers(orders: pl.DataFrame, as_of: str) -> int:
    """Count customers with at least one order in the last 90 days."""
    # Your implementation
    pass

# Finance's definition: Customers with DELIVERED orders totaling > $100 in last 90 days
def finance_active_customers(orders: pl.DataFrame, as_of: str) -> int:
    """Count customers with delivered orders > $100 in the last 90 days."""
    # Your implementation
    pass
```

Then answer:
1. Which definition is "correct"?
2. How would you document these in a semantic layer?
3. What questions should you ask stakeholders?

Write a brief (200-300 word) explanation of how you'd resolve this discrepancy in a real organization.
