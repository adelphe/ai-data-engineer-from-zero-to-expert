# Quiz — 0.3 Tabular Data with Polars & DuckDB

## Question 1

What is the main advantage of Parquet over CSV for large datasets?

- A) Parquet files are human-readable
- B) Parquet uses columnar storage with compression and schema preservation
- C) Parquet is simpler to edit manually
- D) Parquet works with all spreadsheet applications

<details>
<summary>Answer</summary>

**B) Parquet uses columnar storage with compression and schema preservation**

Parquet stores data in columns, enabling efficient compression (often 10x smaller than CSV), fast aggregations (reading only needed columns), and type preservation. CSV files are human-readable but lack schema information and compress poorly.

</details>

---

## Question 2

In Polars, what is the difference between `.collect()` and not calling it after lazy operations?

- A) `.collect()` saves the result to disk
- B) Without `.collect()`, the query plan is built but not executed
- C) `.collect()` converts to pandas
- D) There is no difference

<details>
<summary>Answer</summary>

**B) Without `.collect()`, the query plan is built but not executed**

Lazy evaluation in Polars builds a query plan without executing it. This allows for optimization (predicate pushdown, projection pruning). `.collect()` triggers execution and returns a DataFrame.

</details>

---

## Question 3

What SQL keyword is used to aggregate data into groups?

- A) PARTITION BY
- B) ORDER BY
- C) GROUP BY
- D) COLLECT BY

<details>
<summary>Answer</summary>

**C) GROUP BY**

`GROUP BY` groups rows with the same values in specified columns, allowing aggregate functions like `SUM`, `COUNT`, `AVG` to be applied to each group. `PARTITION BY` is used in window functions, not standard aggregation.

</details>

---

## Question 4

In the following Polars code, what does `.over("customer_id")` do?

```python
df.with_columns(
    pl.col("total").sum().over("customer_id").alias("customer_total")
)
```

- A) Filters to only include the customer_id column
- B) Partitions the data by customer_id for a window function
- C) Orders the data by customer_id
- D) Joins with another table on customer_id

<details>
<summary>Answer</summary>

**B) Partitions the data by customer_id for a window function**

`.over()` creates a window function that computes the aggregation within each partition. Here, it calculates the sum of `total` for each customer, without collapsing rows (unlike `group_by`).

</details>

---

## Question 5

What is semantic clarity (Foundation F3) in the context of data engineering?

- A) Using clear variable names in code
- B) Agreement among stakeholders on what metrics and terms mean
- C) Writing documentation for every function
- D) Using standard SQL syntax

<details>
<summary>Answer</summary>

**B) Agreement among stakeholders on what metrics and terms mean**

Semantic clarity means everyone agrees on definitions. When "revenue" means different things to finance and sales, reports conflict and AI systems produce inconsistent answers. Semantic layers (module 3.7) help enforce single definitions.

</details>

---

## Question 6

What type of join would you use to find customers who have NEVER placed an order?

- A) INNER JOIN
- B) LEFT JOIN with WHERE ... IS NULL
- C) RIGHT JOIN
- D) CROSS JOIN

<details>
<summary>Answer</summary>

**B) LEFT JOIN with WHERE ... IS NULL**

A LEFT JOIN keeps all rows from the left table (customers). By filtering where the right table's key IS NULL, you find rows that had no match—customers with no orders. In Polars, you can use `how="anti"` for this pattern directly.

</details>

---

## Question 7

When comparing results between Polars and SQL, which of these could cause false mismatches?

- A) Different column names
- B) Different row order
- C) Floating-point precision differences
- D) All of the above

<details>
<summary>Answer</summary>

**D) All of the above**

Result comparison must handle: (1) column ordering—reorder to match, (2) row ordering—sort before comparing, (3) precision—use tolerance for floats, (4) naming—compare by position or rename. The `compare_results()` function in `aide.data` handles these.

</details>

---

## Question 8

What does the SQL `HAVING` clause do that `WHERE` cannot?

- A) Filter rows before grouping
- B) Filter groups after aggregation
- C) Sort the results
- D) Join tables

<details>
<summary>Answer</summary>

**B) Filter groups after aggregation**

`WHERE` filters individual rows before `GROUP BY`. `HAVING` filters the grouped results after aggregation. Example: `HAVING SUM(total) > 1000` keeps only groups where the sum exceeds 1000.

</details>

---

## Question 9

What is the purpose of registering a Polars DataFrame in DuckDB?

- A) To convert Polars to pandas
- B) To allow SQL queries against the DataFrame
- C) To save the DataFrame to disk
- D) To improve Polars performance

<details>
<summary>Answer</summary>

**B) To allow SQL queries against the DataFrame**

Registering a DataFrame (via Arrow) makes it accessible as a table in DuckDB. This enables SQL queries against in-memory Polars data without copying—useful for complex queries or validating Polars logic with SQL.

</details>

---

## Question 10

Why might you prefer lazy evaluation when processing a 50GB dataset on a machine with 16GB RAM?

- A) Lazy evaluation is faster for small datasets
- B) Lazy evaluation allows optimization and streaming without loading everything into memory
- C) Lazy evaluation produces more accurate results
- D) Lazy evaluation is required for Parquet files

<details>
<summary>Answer</summary>

**B) Lazy evaluation allows optimization and streaming without loading everything into memory**

With lazy mode (`pl.scan_parquet`), Polars builds a query plan and can: (1) push filters down to read only needed data, (2) project only needed columns, (3) stream results without loading the full dataset. This keeps memory bounded.

</details>

---

## Spaced Review Questions

### From Module 0.1 (Workstation)

**Q: What is the purpose of running `make test` before committing code?**

<details>
<summary>Answer</summary>

Running `make test` ensures your changes don't break existing functionality. It's part of the development workflow: write code, run tests, fix failures, then commit. This prevents pushing broken code to the repository.

</details>

### From Module 0.2 (Python for Data Engineering)

**Q: What does the "fail closed" principle mean for error handling?**

<details>
<summary>Answer</summary>

Fail closed means: when something goes wrong, make it visible rather than hiding it. Instead of silently dropping bad records with `except: pass`, log the error, count failures, or halt processing. This ensures data quality issues are detected, not masked.

</details>
