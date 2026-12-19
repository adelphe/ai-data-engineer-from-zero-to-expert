"""Tests for Lab 0.3: Business Questions in Polars and SQL.

These tests verify that the student's implementation produces correct results.
Each test is worth the points specified in LAB.md.
"""

import duckdb
import polars as pl
import pytest

from aide.data import compare_results, polars_to_duckdb

# Import student's implementation
from modules.L0.tabular.lab.queries import (
    query_avg_by_tier_polars,
    query_avg_by_tier_sql,
    query_customers_no_orders_polars,
    query_customers_no_orders_sql,
    query_high_discount_orders_polars,
    query_high_discount_orders_sql,
    query_monthly_revenue_polars,
    query_monthly_revenue_sql,
    query_order_counts_polars,
    query_order_counts_sql,
    query_revenue_by_region_polars,
    query_revenue_by_region_sql,
    query_running_total_polars,
    query_running_total_sql,
    query_store_ranking_polars,
    query_store_ranking_sql,
    query_top_customers_polars,
    query_top_customers_sql,
    verify_all_queries,
)


@pytest.fixture
def sample_orders() -> pl.DataFrame:
    """Create sample orders for testing."""
    return pl.DataFrame({
        "id": [f"ORD-{i:04d}" for i in range(1, 21)],
        "customer_id": [
            "CUST-001", "CUST-001", "CUST-002", "CUST-003", "CUST-002",
            "CUST-004", "CUST-001", "CUST-005", "CUST-003", "CUST-006",
            "CUST-007", "CUST-008", "CUST-002", "CUST-001", "CUST-003",
            "CUST-009", "CUST-010", "CUST-004", "CUST-005", "CUST-002",
        ],
        "store_id": [
            "STORE-001", "STORE-002", "STORE-001", "STORE-002", "STORE-001",
            "STORE-003", "STORE-002", "STORE-001", "STORE-003", "STORE-002",
            "STORE-001", "STORE-003", "STORE-002", "STORE-001", "STORE-002",
            "STORE-003", "STORE-001", "STORE-002", "STORE-003", "STORE-001",
        ],
        "total": [
            150.0, 275.0, 89.0, 420.0, 55.0,
            310.0, 125.0, 445.0, 180.0, 95.0,
            225.0, 350.0, 175.0, 410.0, 290.0,
            155.0, 500.0, 230.0, 185.0, 320.0,
        ],
        "status": [
            "delivered", "delivered", "cancelled", "shipped", "delivered",
            "delivered", "delivered", "delivered", "delivered", "returned",
            "delivered", "pending", "delivered", "delivered", "delivered",
            "delivered", "delivered", "delivered", "shipped", "delivered",
        ],
        "created_at": [
            "2024-01-15T10:00:00", "2024-01-16T11:00:00", "2024-01-17T09:00:00",
            "2024-01-18T14:00:00", "2024-02-01T10:00:00", "2024-02-05T15:00:00",
            "2024-02-10T12:00:00", "2024-02-15T09:00:00", "2024-02-20T16:00:00",
            "2024-03-01T10:00:00", "2024-03-05T11:00:00", "2024-03-10T14:00:00",
            "2024-03-15T09:00:00", "2024-03-20T16:00:00", "2024-03-25T10:00:00",
            "2024-04-01T11:00:00", "2024-04-10T14:00:00", "2024-04-15T09:00:00",
            "2024-04-20T16:00:00", "2024-04-25T10:00:00",
        ],
    })


@pytest.fixture
def sample_customers() -> pl.DataFrame:
    """Create sample customers for testing."""
    return pl.DataFrame({
        "id": [f"CUST-{i:03d}" for i in range(1, 15)],
        "name": [
            "Alice Smith", "Bob Johnson", "Carol Williams", "David Brown",
            "Eve Davis", "Frank Miller", "Grace Wilson", "Henry Moore",
            "Ivy Taylor", "Jack Anderson", "Kate Thomas", "Leo Jackson",
            "Mia White", "Noah Harris",
        ],
        "email": [f"customer{i}@example.com" for i in range(1, 15)],
        "region": ["EU", "US", "EU", "US", "EU", "UK", "US", "EU", "UK", "US", "EU", "UK", "US", "EU"],
        "tier": [
            "gold", "silver", "bronze", "gold", "silver",
            "bronze", "gold", "silver", "bronze", "gold",
            "silver", "bronze", "gold", "silver",
        ],
    })


@pytest.fixture
def sample_stores() -> pl.DataFrame:
    """Create sample stores for testing."""
    return pl.DataFrame({
        "id": ["STORE-001", "STORE-002", "STORE-003"],
        "name": ["Berlin Flagship", "New York Main", "London Central"],
        "region": ["EU", "US", "UK"],
        "type": ["flagship", "standard", "flagship"],
    })


@pytest.fixture
def sample_order_items() -> pl.DataFrame:
    """Create sample order items for testing."""
    return pl.DataFrame({
        "order_id": [
            "ORD-0001", "ORD-0001", "ORD-0002", "ORD-0003",
            "ORD-0004", "ORD-0005", "ORD-0006", "ORD-0007",
            "ORD-0008", "ORD-0009", "ORD-0010", "ORD-0011",
        ],
        "product_id": [
            "PROD-001", "PROD-002", "PROD-003", "PROD-004",
            "PROD-001", "PROD-002", "PROD-005", "PROD-003",
            "PROD-006", "PROD-001", "PROD-004", "PROD-002",
        ],
        "quantity": [1, 2, 1, 3, 1, 1, 2, 1, 1, 2, 1, 3],
        "unit_price": [
            50.0, 50.0, 275.0, 30.0,
            50.0, 55.0, 155.0, 125.0,
            445.0, 90.0, 95.0, 75.0,
        ],
        "discount": [
            0.0, 0.0, 0.1, 0.0,
            0.25, 0.0, 0.0, 0.0,  # 0.25 = 25% discount
            0.15, 0.0, 0.3, 0.0,  # 0.3 = 30% discount
        ],
    })


@pytest.fixture
def duckdb_conn(
    sample_orders: pl.DataFrame,
    sample_customers: pl.DataFrame,
    sample_stores: pl.DataFrame,
    sample_order_items: pl.DataFrame,
) -> duckdb.DuckDBPyConnection:
    """Create DuckDB connection with registered tables."""
    conn = duckdb.connect()
    polars_to_duckdb(sample_orders, conn, "orders")
    polars_to_duckdb(sample_customers, conn, "customers")
    polars_to_duckdb(sample_stores, conn, "stores")
    polars_to_duckdb(sample_order_items, conn, "order_items")
    return conn


# =============================================================================
# Test 1: Revenue by Region (10 points)
# =============================================================================


def test_revenue_by_region(
    sample_orders: pl.DataFrame,
    sample_stores: pl.DataFrame,
    duckdb_conn: duckdb.DuckDBPyConnection,
) -> None:
    """Test revenue by region calculation. Worth 10 points."""
    # Run Polars version
    polars_result = query_revenue_by_region_polars(sample_orders, sample_stores)

    # Run SQL version
    sql_result = query_revenue_by_region_sql(duckdb_conn)

    # Verify columns
    assert "region" in polars_result.columns, "Missing 'region' column"
    assert "revenue" in sql_result.columns, "Missing 'revenue' column"

    # Verify results match
    comparison = compare_results(polars_result, sql_result, sort_by=["region"])
    assert comparison["match"], f"Results don't match: {comparison['details']}"

    # Verify correctness (manual calculation for delivered orders)
    # EU (STORE-001): 150 + 55 + 445 + 225 + 410 + 500 + 320 = 2105
    # UK (STORE-003): 310 + 180 + 155 = 645
    # US (STORE-002): 275 + 125 + 175 + 290 + 230 = 1095
    eu_revenue = polars_result.filter(pl.col("region") == "EU")["revenue"][0]
    assert abs(eu_revenue - 2105.0) < 0.01, f"EU revenue incorrect: {eu_revenue}"


# =============================================================================
# Test 2: Top Customers (10 points)
# =============================================================================


def test_top_customers(
    sample_orders: pl.DataFrame,
    sample_customers: pl.DataFrame,
    duckdb_conn: duckdb.DuckDBPyConnection,
) -> None:
    """Test top 10 customers by order value. Worth 10 points."""
    polars_result = query_top_customers_polars(sample_orders, sample_customers)
    sql_result = query_top_customers_sql(duckdb_conn)

    # Verify columns
    assert "customer_id" in polars_result.columns
    assert "name" in polars_result.columns
    assert "total_spent" in polars_result.columns

    # Verify limit
    assert len(polars_result) <= 10, "Should return at most 10 customers"

    # Verify sorted descending
    totals = polars_result["total_spent"].to_list()
    assert totals == sorted(totals, reverse=True), "Should be sorted by total_spent descending"

    # Verify match (sort by customer_id for comparison)
    comparison = compare_results(polars_result, sql_result, sort_by=["customer_id"])
    assert comparison["match"], f"Results don't match: {comparison['details']}"


# =============================================================================
# Test 3: Order Counts (10 points)
# =============================================================================


def test_order_counts(
    sample_orders: pl.DataFrame,
    duckdb_conn: duckdb.DuckDBPyConnection,
) -> None:
    """Test order count by status. Worth 10 points."""
    polars_result = query_order_counts_polars(sample_orders)
    sql_result = query_order_counts_sql(duckdb_conn)

    # Verify columns
    assert "status" in polars_result.columns
    assert "count" in polars_result.columns

    # Verify match
    comparison = compare_results(polars_result, sql_result, sort_by=["status"])
    assert comparison["match"], f"Results don't match: {comparison['details']}"

    # Verify correctness
    # cancelled: 1, delivered: 15, pending: 1, returned: 1, shipped: 2
    delivered_count = polars_result.filter(pl.col("status") == "delivered")["count"][0]
    assert delivered_count == 15, f"Delivered count incorrect: {delivered_count}"


# =============================================================================
# Test 4: Average by Tier (10 points)
# =============================================================================


def test_avg_by_tier(
    sample_orders: pl.DataFrame,
    sample_customers: pl.DataFrame,
    duckdb_conn: duckdb.DuckDBPyConnection,
) -> None:
    """Test average order value by tier. Worth 10 points."""
    polars_result = query_avg_by_tier_polars(sample_orders, sample_customers)
    sql_result = query_avg_by_tier_sql(duckdb_conn)

    # Verify columns
    assert "tier" in polars_result.columns
    assert "avg_order_value" in polars_result.columns

    # Verify match
    comparison = compare_results(polars_result, sql_result, sort_by=["tier"])
    assert comparison["match"], f"Results don't match: {comparison['details']}"

    # Verify all tiers present (bronze, gold, silver)
    tiers = set(polars_result["tier"].to_list())
    assert tiers == {"bronze", "gold", "silver"}, f"Missing tiers: {tiers}"


# =============================================================================
# Test 5: Monthly Revenue (10 points)
# =============================================================================


def test_monthly_revenue(
    sample_orders: pl.DataFrame,
    duckdb_conn: duckdb.DuckDBPyConnection,
) -> None:
    """Test monthly revenue calculation. Worth 10 points."""
    polars_result = query_monthly_revenue_polars(sample_orders)
    sql_result = query_monthly_revenue_sql(duckdb_conn)

    # Verify columns
    assert "year_month" in polars_result.columns
    assert "revenue" in polars_result.columns

    # Verify format (YYYY-MM)
    first_month = polars_result["year_month"][0]
    assert len(first_month) == 7, f"Expected YYYY-MM format, got: {first_month}"
    assert first_month[4] == "-", f"Expected YYYY-MM format, got: {first_month}"

    # Verify sorted chronologically
    months = polars_result["year_month"].to_list()
    assert months == sorted(months), "Should be sorted chronologically"

    # Verify match
    comparison = compare_results(polars_result, sql_result, sort_by=["year_month"])
    assert comparison["match"], f"Results don't match: {comparison['details']}"


# =============================================================================
# Test 6: Customers with No Orders (10 points)
# =============================================================================


def test_customers_no_orders(
    sample_orders: pl.DataFrame,
    sample_customers: pl.DataFrame,
    duckdb_conn: duckdb.DuckDBPyConnection,
) -> None:
    """Test finding customers with no orders. Worth 10 points."""
    polars_result = query_customers_no_orders_polars(sample_orders, sample_customers)
    sql_result = query_customers_no_orders_sql(duckdb_conn)

    # Verify columns
    assert "customer_id" in polars_result.columns
    assert "name" in polars_result.columns

    # Verify match
    comparison = compare_results(polars_result, sql_result, sort_by=["customer_id"])
    assert comparison["match"], f"Results don't match: {comparison['details']}"

    # Verify correctness - customers 11-14 have no orders
    no_order_ids = set(polars_result["customer_id"].to_list())
    expected = {"CUST-011", "CUST-012", "CUST-013", "CUST-014"}
    assert no_order_ids == expected, f"Wrong customers: {no_order_ids}"


# =============================================================================
# Test 7: High-Discount Orders (10 points)
# =============================================================================


def test_high_discount_orders(
    sample_order_items: pl.DataFrame,
    duckdb_conn: duckdb.DuckDBPyConnection,
) -> None:
    """Test finding high-discount orders. Worth 10 points."""
    polars_result = query_high_discount_orders_polars(sample_order_items)
    sql_result = query_high_discount_orders_sql(duckdb_conn)

    # Verify columns
    assert "order_id" in polars_result.columns
    assert "max_discount" in polars_result.columns

    # Verify match
    comparison = compare_results(polars_result, sql_result, sort_by=["order_id"])
    assert comparison["match"], f"Results don't match: {comparison['details']}"

    # Verify correctness - orders with discount > 0.2
    # ORD-0004 has 0.25, ORD-0010 has 0.3
    high_discount_orders = set(polars_result["order_id"].to_list())
    assert "ORD-0004" in high_discount_orders
    assert "ORD-0010" in high_discount_orders


# =============================================================================
# Test 8: Running Total (10 points)
# =============================================================================


def test_running_total(
    sample_orders: pl.DataFrame,
    duckdb_conn: duckdb.DuckDBPyConnection,
) -> None:
    """Test running total calculation. Worth 10 points."""
    polars_result = query_running_total_polars(sample_orders)
    sql_result = query_running_total_sql(duckdb_conn)

    # Verify columns
    assert "order_id" in polars_result.columns
    assert "customer_id" in polars_result.columns
    assert "total" in polars_result.columns
    assert "running_total" in polars_result.columns

    # Verify match
    comparison = compare_results(
        polars_result, sql_result, sort_by=["customer_id", "order_id"]
    )
    assert comparison["match"], f"Results don't match: {comparison['details']}"

    # Verify running total logic for CUST-001
    cust1 = polars_result.filter(pl.col("customer_id") == "CUST-001").sort("order_id")
    running_totals = cust1["running_total"].to_list()
    # Each running total should be cumulative sum of previous totals
    totals = cust1["total"].to_list()
    expected_running = []
    cumsum = 0
    for t in totals:
        cumsum += t
        expected_running.append(cumsum)

    for i, (actual, expected) in enumerate(zip(running_totals, expected_running)):
        assert abs(actual - expected) < 0.01, (
            f"Running total mismatch at position {i}: {actual} != {expected}"
        )


# =============================================================================
# Test 9: Store Ranking (10 points)
# =============================================================================


def test_store_ranking(
    sample_orders: pl.DataFrame,
    sample_stores: pl.DataFrame,
    duckdb_conn: duckdb.DuckDBPyConnection,
) -> None:
    """Test store ranking within region. Worth 10 points."""
    polars_result = query_store_ranking_polars(sample_orders, sample_stores)
    sql_result = query_store_ranking_sql(duckdb_conn)

    # Verify columns
    assert "store_id" in polars_result.columns
    assert "store_name" in polars_result.columns
    assert "region" in polars_result.columns
    assert "revenue" in polars_result.columns
    assert "rank" in polars_result.columns

    # Verify match
    comparison = compare_results(
        polars_result, sql_result, sort_by=["region", "store_id"]
    )
    assert comparison["match"], f"Results don't match: {comparison['details']}"

    # Verify ranking logic - each region should have rank 1
    for region in ["EU", "UK", "US"]:
        region_ranks = polars_result.filter(pl.col("region") == region)["rank"].to_list()
        assert 1 in region_ranks, f"Region {region} missing rank 1"


# =============================================================================
# Test 10: All Queries Match (10 points)
# =============================================================================


def test_all_queries_match(
    sample_orders: pl.DataFrame,
    sample_customers: pl.DataFrame,
    sample_stores: pl.DataFrame,
    sample_order_items: pl.DataFrame,
) -> None:
    """Test that verify_all_queries returns True. Worth 10 points."""
    result = verify_all_queries(
        sample_orders, sample_customers, sample_stores, sample_order_items
    )
    assert result is True, "verify_all_queries should return True when all queries match"
