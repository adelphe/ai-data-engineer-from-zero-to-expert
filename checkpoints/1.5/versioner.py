"""Checkpoint for Lab 1.5 — Versioning & Time Travel.

This is the reference implementation. Install it with:
    make checkpoint M=1.5

It allows you to continue with later modules even if you're stuck.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import polars as pl

from aide.lakehouse import IcebergTableManager, SchemaEvolution
from aide.version import Change, ContentAddressedStore


def setup_store(store_path: Path) -> ContentAddressedStore:
    """Create a content-addressed store."""
    return ContentAddressedStore(root=store_path)


def snapshot_dataset(
    store: ContentAddressedStore,
    data_path: Path,
    message: str = "",
) -> str:
    """Create a snapshot of a data directory."""
    return store.snapshot(data_path, message=message)


def add_new_data(data_path: Path) -> None:
    """Add a new data file to the data directory."""
    new_orders = pl.DataFrame({
        "order_id": [f"ORD-{i:08d}" for i in range(100, 150)],
        "customer_id": [f"CUST-{i % 10:08d}" for i in range(100, 150)],
        "amount": [150.0 + i * 10 for i in range(50)],
        "status": ["pending"] * 25 + ["shipped"] * 25,
    })
    orders_dir = data_path / "orders"
    orders_dir.mkdir(parents=True, exist_ok=True)
    new_orders.write_parquet(orders_dir / "week2.parquet")


def compare_versions(
    store: ContentAddressedStore,
    old_id: str,
    new_id: str,
) -> list[Change]:
    """Compare two snapshots and return changes."""
    return store.diff(old_id, new_id)


def checkout_version(
    store: ContentAddressedStore,
    snapshot_id: str,
    dest_path: Path,
) -> None:
    """Restore a snapshot to a destination directory."""
    store.checkout(snapshot_id, dest_path)


def create_iceberg_table(
    warehouse: Path,
    table_name: str,
    df: pl.DataFrame,
) -> IcebergTableManager:
    """Create an Iceberg table from a DataFrame."""
    manager = IcebergTableManager(warehouse=warehouse)
    manager.create_table(table_name, df)
    return manager


def append_data_and_time_travel(
    manager: IcebergTableManager,
    table_name: str,
    new_df: pl.DataFrame,
) -> dict[str, Any]:
    """Append data and demonstrate time travel."""
    snapshots = manager.list_snapshots(table_name)
    first_snapshot_id = snapshots[0].snapshot_id
    manager.append(table_name, new_df)
    current_df = manager.read(table_name)
    historical_df = manager.read_as_of(table_name, snapshot_id=first_snapshot_id)
    return {
        "current_count": len(current_df),
        "historical_count": len(historical_df),
        "first_snapshot_id": first_snapshot_id,
    }


def evolve_table_schema(
    manager: IcebergTableManager,
    table_name: str,
    column_name: str,
    column_type: str,
) -> SchemaEvolution:
    """Add a new column to a table."""
    return manager.add_column(table_name, column_name, column_type)
