"""Solution for Lab 0.3: Business Questions in Polars and SQL.

This is the reference implementation. Students implement their own
version in modules/L0/tabular/lab/queries.py.
"""

import duckdb
import polars as pl

from aide.data import compare_results, duckdb_to_polars, polars_to_duckdb


# =============================================================================
# Task 1: Total Revenue by Region
# =============================================================================


def query_revenue_by_region_polars(orders: pl.DataFrame, stores: pl.DataFrame) -> pl.DataFrame:
    """Calculate total revenue by region for delivered orders."""
    return (
        orders.filter(pl.col("status") == "delivered")
        .join(stores, left_on="store_id", right_on="id")
        .group_by("region")
        .agg(pl.col("total").sum().alias("revenue"))
        .sort("region")
    )


def query_revenue_by_region_sql(conn: duckdb.DuckDBPyConnection) -> pl.DataFrame:
    """Calculate total revenue by region for delivered orders using SQL."""
    return duckdb_to_polars(
        conn,
        """
        SELECT s.region, SUM(o.total) as revenue
        FROM orders o
        JOIN stores s ON o.store_id = s.id
        WHERE o.status = 'delivered'
        GROUP BY s.region
        ORDER BY s.region
        """,
    )


# =============================================================================
# Task 2: Top 10 Customers by Order Value
# =============================================================================


def query_top_customers_polars(
    orders: pl.DataFrame, customers: pl.DataFrame
) -> pl.DataFrame:
    """Find top 10 customers by total order value."""
    return (
        orders.group_by("customer_id")
        .agg(pl.col("total").sum().alias("total_spent"))
        .join(customers, left_on="customer_id", right_on="id")
        .select(["customer_id", "name", "total_spent"])
        .sort("total_spent", descending=True)
        .head(10)
    )


def query_top_customers_sql(conn: duckdb.DuckDBPyConnection) -> pl.DataFrame:
    """Find top 10 customers by total order value using SQL."""
    return duckdb_to_polars(
        conn,
        """
        SELECT o.customer_id, c.name, SUM(o.total) as total_spent
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        GROUP BY o.customer_id, c.name
        ORDER BY total_spent DESC
        LIMIT 10
        """,
    )


# =============================================================================
# Task 3: Order Count by Status
# =============================================================================


def query_order_counts_polars(orders: pl.DataFrame) -> pl.DataFrame:
    """Count orders by status."""
    return (
        orders.group_by("status")
        .agg(pl.len().alias("count"))
        .sort("status")
    )


def query_order_counts_sql(conn: duckdb.DuckDBPyConnection) -> pl.DataFrame:
    """Count orders by status using SQL."""
    return duckdb_to_polars(
        conn,
        """
        SELECT status, COUNT(*) as count
        FROM orders
        GROUP BY status
        ORDER BY status
        """,
    )


# =============================================================================
# Task 4: Average Order Value by Customer Tier
# =============================================================================


def query_avg_by_tier_polars(
    orders: pl.DataFrame, customers: pl.DataFrame
) -> pl.DataFrame:
    """Calculate average order value by customer tier."""
    return (
        orders.join(customers, left_on="customer_id", right_on="id")
        .group_by("tier")
        .agg(pl.col("total").mean().alias("avg_order_value"))
        .sort("tier")
    )


def query_avg_by_tier_sql(conn: duckdb.DuckDBPyConnection) -> pl.DataFrame:
    """Calculate average order value by customer tier using SQL."""
    return duckdb_to_polars(
        conn,
        """
        SELECT c.tier, AVG(o.total) as avg_order_value
        FROM orders o
        JOIN customers c ON o.customer_id = c.id
        GROUP BY c.tier
        ORDER BY c.tier
        """,
    )


# =============================================================================
# Task 5: Monthly Revenue Trend
# =============================================================================


def query_monthly_revenue_polars(orders: pl.DataFrame) -> pl.DataFrame:
    """Calculate total revenue by year-month."""
    return (
        orders.with_columns(pl.col("created_at").str.slice(0, 7).alias("year_month"))
        .group_by("year_month")
        .agg(pl.col("total").sum().alias("revenue"))
        .sort("year_month")
    )


def query_monthly_revenue_sql(conn: duckdb.DuckDBPyConnection) -> pl.DataFrame:
    """Calculate total revenue by year-month using SQL."""
    return duckdb_to_polars(
        conn,
        """
        SELECT strftime(created_at::TIMESTAMP, '%Y-%m') as year_month,
               SUM(total) as revenue
        FROM orders
        GROUP BY year_month
        ORDER BY year_month
        """,
    )


# =============================================================================
# Task 6: Customers with No Orders
# =============================================================================


def query_customers_no_orders_polars(
    orders: pl.DataFrame, customers: pl.DataFrame
) -> pl.DataFrame:
    """Find customers who have never placed an order."""
    customers_with_orders = orders.select("customer_id").unique()
    return (
        customers.join(
            customers_with_orders,
            left_on="id",
            right_on="customer_id",
            how="anti",
        )
        .select([pl.col("id").alias("customer_id"), "name"])
        .sort("customer_id")
    )


def query_customers_no_orders_sql(conn: duckdb.DuckDBPyConnection) -> pl.DataFrame:
    """Find customers who have never placed an order using SQL."""
    return duckdb_to_polars(
        conn,
        """
        SELECT c.id as customer_id, c.name
        FROM customers c
        LEFT JOIN orders o ON c.id = o.customer_id
        WHERE o.id IS NULL
        ORDER BY c.id
        """,
    )


# =============================================================================
# Task 7: High-Discount Orders
# =============================================================================


def query_high_discount_orders_polars(order_items: pl.DataFrame) -> pl.DataFrame:
    """Find orders containing items with discount > 20%."""
    return (
        order_items.group_by("order_id")
        .agg(pl.col("discount").max().alias("max_discount"))
        .filter(pl.col("max_discount") > 0.2)
        .sort("order_id")
    )


def query_high_discount_orders_sql(conn: duckdb.DuckDBPyConnection) -> pl.DataFrame:
    """Find orders containing items with discount > 20% using SQL."""
    return duckdb_to_polars(
        conn,
        """
        SELECT order_id, MAX(discount) as max_discount
        FROM order_items
        GROUP BY order_id
        HAVING MAX(discount) > 0.2
        ORDER BY order_id
        """,
    )


# =============================================================================
# Task 8: Running Total by Customer
# =============================================================================


def query_running_total_polars(orders: pl.DataFrame) -> pl.DataFrame:
    """Calculate running total of order amounts per customer."""
    return (
        orders.sort(["customer_id", "created_at"])
        .with_columns(
            pl.col("total")
            .cum_sum()
            .over("customer_id")
            .alias("running_total")
        )
        .select([
            pl.col("id").alias("order_id"),
            "customer_id",
            "total",
            "running_total",
        ])
    )


def query_running_total_sql(conn: duckdb.DuckDBPyConnection) -> pl.DataFrame:
    """Calculate running total of order amounts per customer using SQL."""
    return duckdb_to_polars(
        conn,
        """
        SELECT
            id as order_id,
            customer_id,
            total,
            SUM(total) OVER (
                PARTITION BY customer_id
                ORDER BY created_at
                ROWS UNBOUNDED PRECEDING
            ) as running_total
        FROM orders
        ORDER BY customer_id, created_at
        """,
    )


# =============================================================================
# Task 9: Store Performance Ranking
# =============================================================================


def query_store_ranking_polars(
    orders: pl.DataFrame, stores: pl.DataFrame
) -> pl.DataFrame:
    """Rank stores by total revenue within their region."""
    store_revenue = (
        orders.group_by("store_id")
        .agg(pl.col("total").sum().alias("revenue"))
        .join(stores, left_on="store_id", right_on="id")
        .select([
            "store_id",
            pl.col("name").alias("store_name"),
            "region",
            "revenue",
        ])
    )

    return (
        store_revenue.with_columns(
            pl.col("revenue")
            .rank(method="ordinal", descending=True)
            .over("region")
            .alias("rank")
        )
        .sort(["region", "rank"])
    )


def query_store_ranking_sql(conn: duckdb.DuckDBPyConnection) -> pl.DataFrame:
    """Rank stores by total revenue within their region using SQL."""
    return duckdb_to_polars(
        conn,
        """
        WITH store_revenue AS (
            SELECT
                s.id as store_id,
                s.name as store_name,
                s.region,
                SUM(o.total) as revenue
            FROM orders o
            JOIN stores s ON o.store_id = s.id
            GROUP BY s.id, s.name, s.region
        )
        SELECT
            store_id,
            store_name,
            region,
            revenue,
            RANK() OVER (PARTITION BY region ORDER BY revenue DESC) as rank
        FROM store_revenue
        ORDER BY region, rank
        """,
    )


# =============================================================================
# Task 10: Verification Function
# =============================================================================


def verify_all_queries(
    orders: pl.DataFrame,
    customers: pl.DataFrame,
    stores: pl.DataFrame,
    order_items: pl.DataFrame,
) -> bool:
    """Verify all Polars and SQL queries produce matching results."""
    # Set up DuckDB connection
    conn = duckdb.connect()
    polars_to_duckdb(orders, conn, "orders")
    polars_to_duckdb(customers, conn, "customers")
    polars_to_duckdb(stores, conn, "stores")
    polars_to_duckdb(order_items, conn, "order_items")

    all_match = True

    # Query 1: Revenue by region
    p1 = query_revenue_by_region_polars(orders, stores)
    s1 = query_revenue_by_region_sql(conn)
    if not compare_results(p1, s1, sort_by=["region"])["match"]:
        all_match = False

    # Query 2: Top customers
    p2 = query_top_customers_polars(orders, customers)
    s2 = query_top_customers_sql(conn)
    if not compare_results(p2, s2, sort_by=["customer_id"])["match"]:
        all_match = False

    # Query 3: Order counts
    p3 = query_order_counts_polars(orders)
    s3 = query_order_counts_sql(conn)
    if not compare_results(p3, s3, sort_by=["status"])["match"]:
        all_match = False

    # Query 4: Average by tier
    p4 = query_avg_by_tier_polars(orders, customers)
    s4 = query_avg_by_tier_sql(conn)
    if not compare_results(p4, s4, sort_by=["tier"])["match"]:
        all_match = False

    # Query 5: Monthly revenue
    p5 = query_monthly_revenue_polars(orders)
    s5 = query_monthly_revenue_sql(conn)
    if not compare_results(p5, s5, sort_by=["year_month"])["match"]:
        all_match = False

    # Query 6: Customers with no orders
    p6 = query_customers_no_orders_polars(orders, customers)
    s6 = query_customers_no_orders_sql(conn)
    if not compare_results(p6, s6, sort_by=["customer_id"])["match"]:
        all_match = False

    # Query 7: High-discount orders
    p7 = query_high_discount_orders_polars(order_items)
    s7 = query_high_discount_orders_sql(conn)
    if not compare_results(p7, s7, sort_by=["order_id"])["match"]:
        all_match = False

    # Query 8: Running total
    p8 = query_running_total_polars(orders)
    s8 = query_running_total_sql(conn)
    if not compare_results(p8, s8, sort_by=["customer_id", "order_id"])["match"]:
        all_match = False

    # Query 9: Store ranking
    p9 = query_store_ranking_polars(orders, stores)
    s9 = query_store_ranking_sql(conn)
    if not compare_results(p9, s9, sort_by=["region", "store_id"])["match"]:
        all_match = False

    return all_match
