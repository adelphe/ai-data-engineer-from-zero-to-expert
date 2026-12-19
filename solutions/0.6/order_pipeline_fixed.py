"""Order Processing Pipeline - Fixed Version.

This is the corrected version of the AI-generated pipeline.
All 5 bugs have been fixed:
1. calculate_daily_revenue: Changed mean() to sum()
2. filter_orders_by_date: Changed < to <= for inclusive end date
3. calculate_return_rate: Added zero-division protection
4. export_summary: Changed 'compress' to 'compression'
5. Secrets: Moved to environment variables
"""

import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import polars as pl


@dataclass
class OrderSummary:
    """Summary statistics for orders."""

    total_orders: int
    total_revenue: float
    average_order_value: float
    return_rate: float


def load_orders(csv_path: Path) -> pl.DataFrame:
    """Load orders from a CSV file."""
    return pl.read_csv(csv_path)


def calculate_daily_revenue(orders: pl.DataFrame) -> pl.DataFrame:
    """Calculate daily revenue from orders.

    FIX #1: Changed mean() to sum() for revenue calculation.
    """
    return (
        orders.group_by("order_date")
        .agg(
            [
                pl.col("total").sum().alias("revenue"),  # FIXED: sum instead of mean
                pl.col("order_id").count().alias("order_count"),
            ]
        )
        .sort("order_date")
    )


def filter_orders_by_date(
    orders: pl.DataFrame,
    start_date: date,
    end_date: date,
) -> pl.DataFrame:
    """Filter orders to a specific date range (inclusive).

    FIX #2: Changed < to <= for inclusive end date.
    """
    orders = orders.with_columns(pl.col("order_date").str.to_date().alias("order_date_parsed"))

    return orders.filter(
        (pl.col("order_date_parsed") >= start_date)
        & (pl.col("order_date_parsed") <= end_date)  # FIXED: <= for inclusive
    ).drop("order_date_parsed")


def calculate_return_rate(orders: pl.DataFrame) -> float:
    """Calculate the return rate.

    FIX #3: Added zero-division protection for empty DataFrames.
    """
    total_orders = len(orders)

    # FIXED: Handle empty DataFrame
    if total_orders == 0:
        return 0.0

    returned_orders = orders.filter(pl.col("status") == "returned").height
    return returned_orders / total_orders


def summarize_orders(orders: pl.DataFrame) -> OrderSummary:
    """Generate summary statistics for orders."""
    total_orders = len(orders)
    total_revenue = orders["total"].sum() if total_orders > 0 else 0.0
    average_order_value = total_revenue / total_orders if total_orders > 0 else 0.0

    return OrderSummary(
        total_orders=total_orders,
        total_revenue=float(total_revenue),
        average_order_value=float(average_order_value),
        return_rate=calculate_return_rate(orders),
    )


def export_summary(
    daily_revenue: pl.DataFrame,
    output_path: Path,
    compress: bool = True,
) -> None:
    """Export daily revenue summary to CSV.

    FIX #4: Changed 'compress' to 'compression' parameter.
    """
    if compress:
        daily_revenue.write_csv(output_path, compression="gzip")  # FIXED: compression
    else:
        daily_revenue.write_csv(output_path)


def process_orders(
    input_path: Path,
    output_path: Path,
    start_date: date | None = None,
    end_date: date | None = None,
) -> OrderSummary:
    """Main pipeline: load, filter, summarize, and export orders."""
    orders = load_orders(input_path)

    if start_date and end_date:
        orders = filter_orders_by_date(orders, start_date, end_date)

    daily_revenue = calculate_daily_revenue(orders)
    export_summary(daily_revenue, output_path, compress=False)

    return summarize_orders(orders)


# FIX #5: Secrets loaded from environment variables
def get_database_url() -> str:
    """Get database URL from environment variable."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise ValueError("DATABASE_URL environment variable not set")
    return url


def get_api_key() -> str:
    """Get API key from environment variable."""
    key = os.environ.get("NORTHPEAK_API_KEY")
    if not key:
        raise ValueError("NORTHPEAK_API_KEY environment variable not set")
    return key


def validate_order(order_id: str) -> bool:
    """Validate an order against the external service."""
    # In production, would use get_api_key() to authenticate
    return order_id.startswith("ORD-")
