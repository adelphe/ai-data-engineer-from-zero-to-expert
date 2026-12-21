"""Generate test data for Lab 1.5 - Versioning & Time Travel.

Creates sample orders data in two versions:
- Version 1: Initial orders (week 1)
- Version 2: Updated orders (weeks 1-2)

This simulates a common scenario where data is updated over time
and we need to track versions.

Usage:
    python modules/L1/versioning/lab/generate_data.py
"""

from __future__ import annotations

import json
import random
from datetime import datetime, timedelta
from pathlib import Path

import polars as pl


def generate_orders(
    num_orders: int,
    start_date: datetime,
    seed: int = 42,
) -> pl.DataFrame:
    """Generate synthetic order data.

    Args:
        num_orders: Number of orders to generate.
        start_date: Start date for order timestamps.
        seed: Random seed for reproducibility.

    Returns:
        Polars DataFrame with order data.
    """
    rng = random.Random(seed)

    orders = []
    for i in range(num_orders):
        order_date = start_date + timedelta(
            days=rng.randint(0, 6),
            hours=rng.randint(8, 20),
            minutes=rng.randint(0, 59),
        )

        orders.append({
            "order_id": f"ORD-{i:08d}",
            "customer_id": f"CUST-{rng.randint(1, 1000):08d}",
            "product_id": f"PROD-{rng.randint(1, 500):06d}",
            "quantity": rng.randint(1, 10),
            "unit_price": round(rng.uniform(10, 500), 2),
            "total_amount": 0.0,  # Calculated below
            "order_date": order_date.isoformat(),
            "status": rng.choice(["pending", "shipped", "delivered", "cancelled"]),
            "region": rng.choice(["EU", "UK", "US"]),
        })

        # Calculate total
        orders[-1]["total_amount"] = round(
            orders[-1]["quantity"] * orders[-1]["unit_price"],
            2,
        )

    return pl.DataFrame(orders)


def generate_lab_data(output_dir: Path, seed: int = 42) -> None:
    """Generate all data needed for Lab 1.5.

    Creates:
    - data/orders/week1.parquet: Initial orders (100 orders)
    - data_v2/orders/week1.parquet: Same as v1 but slightly modified
    - data_v2/orders/week2.parquet: Additional week 2 orders (50 orders)

    Args:
        output_dir: Base directory for output.
        seed: Random seed.
    """
    # Create directories
    data_v1 = output_dir / "data" / "orders"
    data_v2 = output_dir / "data_v2" / "orders"
    data_v1.mkdir(parents=True, exist_ok=True)
    data_v2.mkdir(parents=True, exist_ok=True)

    # Generate week 1 data
    week1_start = datetime(2024, 1, 1)
    week1_df = generate_orders(100, week1_start, seed=seed)

    # Save version 1
    week1_df.write_parquet(data_v1 / "week1.parquet")
    print(f"Created: {data_v1 / 'week1.parquet'} ({len(week1_df)} rows)")

    # For version 2, modify some orders (simulate updates)
    # Change status of some orders
    week1_modified = week1_df.with_columns(
        pl.when(pl.col("order_id").is_in([f"ORD-{i:08d}" for i in range(0, 10)]))
        .then(pl.lit("delivered"))
        .otherwise(pl.col("status"))
        .alias("status")
    )

    # Save modified week 1 to v2
    week1_modified.write_parquet(data_v2 / "week1.parquet")
    print(f"Created: {data_v2 / 'week1.parquet'} ({len(week1_modified)} rows, modified)")

    # Generate week 2 data (new orders)
    week2_start = datetime(2024, 1, 8)
    week2_df = generate_orders(50, week2_start, seed=seed + 1)

    # Adjust order IDs to continue from week 1
    week2_df = week2_df.with_columns(
        pl.col("order_id").str.replace(
            r"ORD-(\d{8})",
            lambda s: f"ORD-{int(s.group(1)) + 100:08d}",
        )
    )

    week2_df.write_parquet(data_v2 / "week2.parquet")
    print(f"Created: {data_v2 / 'week2.parquet'} ({len(week2_df)} rows)")

    # Also create a simple JSON metadata file
    metadata = {
        "generated_at": datetime.now().isoformat(),
        "seed": seed,
        "versions": {
            "v1": {
                "files": ["orders/week1.parquet"],
                "total_orders": len(week1_df),
            },
            "v2": {
                "files": ["orders/week1.parquet", "orders/week2.parquet"],
                "total_orders": len(week1_modified) + len(week2_df),
            },
        },
    }

    metadata_path = output_dir / "metadata.json"
    with open(metadata_path, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"Created: {metadata_path}")


def main() -> None:
    """Main entry point."""
    # Determine output directory (relative to lab)
    script_dir = Path(__file__).parent
    output_dir = script_dir / "test_data"

    print(f"Generating lab data in: {output_dir}")
    generate_lab_data(output_dir)
    print("Done!")


if __name__ == "__main__":
    main()
