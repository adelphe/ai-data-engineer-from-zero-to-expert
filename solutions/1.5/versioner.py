"""Solution for Lab 1.5 - Versioning & Time Travel.

This module demonstrates content-addressed storage and Iceberg time travel.
Run with: python solutions/L1/versioning/versioner.py
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import polars as pl

from aide.lakehouse import IcebergTableManager, SchemaEvolution
from aide.version import Change, ContentAddressedStore


# =============================================================================
# Task 1: Set up content-addressed store
# =============================================================================


def setup_store(store_path: Path) -> ContentAddressedStore:
    """Create a content-addressed store.

    The store provides hash-based versioning for data directories.
    It creates the necessary directories (objects/, snapshots/) automatically.

    Args:
        store_path: Path to store root directory.

    Returns:
        Initialized ContentAddressedStore.
    """
    return ContentAddressedStore(root=store_path)


# =============================================================================
# Task 2: Snapshot a data directory
# =============================================================================


def snapshot_dataset(
    store: ContentAddressedStore,
    data_path: Path,
    message: str = "",
) -> str:
    """Create a snapshot of a data directory.

    The snapshot captures all files in the directory, their hashes,
    and metadata. The snapshot ID is derived from the content,
    so identical data produces identical IDs.

    Args:
        store: Content-addressed store.
        data_path: Path to data directory to snapshot.
        message: Description of this version.

    Returns:
        Snapshot ID (SHA-256 hash).
    """
    snapshot_id = store.snapshot(data_path, message=message)
    return snapshot_id


# =============================================================================
# Task 3: Add new data
# =============================================================================


def add_new_data(data_path: Path) -> None:
    """Add a new data file to the data directory.

    This simulates the typical workflow where new data arrives
    and needs to be added to an existing dataset.

    Args:
        data_path: Path to data directory.
    """
    # Create new orders for week 2
    new_orders = pl.DataFrame({
        "order_id": [f"ORD-{i:08d}" for i in range(100, 150)],
        "customer_id": [f"CUST-{i % 10:08d}" for i in range(100, 150)],
        "amount": [150.0 + i * 10 for i in range(50)],
        "status": ["pending"] * 25 + ["shipped"] * 25,
    })

    # Ensure directory exists
    orders_dir = data_path / "orders"
    orders_dir.mkdir(parents=True, exist_ok=True)

    # Save to new file
    new_orders.write_parquet(orders_dir / "week2.parquet")


# =============================================================================
# Task 4: Compare versions
# =============================================================================


def compare_versions(
    store: ContentAddressedStore,
    old_id: str,
    new_id: str,
) -> list[Change]:
    """Compare two snapshots and return changes.

    Returns a list of changes between versions:
    - ADDED: New files in new version
    - DELETED: Files removed from new version
    - MODIFIED: Files with different content

    Args:
        store: Content-addressed store.
        old_id: ID of older snapshot.
        new_id: ID of newer snapshot.

    Returns:
        List of Change objects describing differences.
    """
    return store.diff(old_id, new_id)


# =============================================================================
# Task 5: Checkout version
# =============================================================================


def checkout_version(
    store: ContentAddressedStore,
    snapshot_id: str,
    dest_path: Path,
) -> None:
    """Restore a snapshot to a destination directory.

    Copies all files from the snapshot to the destination,
    recreating the original directory structure.

    Args:
        store: Content-addressed store.
        snapshot_id: ID of snapshot to restore.
        dest_path: Where to restore files.
    """
    store.checkout(snapshot_id, dest_path)


# =============================================================================
# Task 6: Create Iceberg table
# =============================================================================


def create_iceberg_table(
    warehouse: Path,
    table_name: str,
    df: pl.DataFrame,
) -> IcebergTableManager:
    """Create an Iceberg table from a DataFrame.

    Iceberg provides time travel, schema evolution, and ACID transactions.
    The table is created with the DataFrame's schema.

    Args:
        warehouse: Path to warehouse directory.
        table_name: Name for the table.
        df: Initial data to load.

    Returns:
        IcebergTableManager for managing the table.
    """
    manager = IcebergTableManager(warehouse=warehouse)
    manager.create_table(table_name, df)
    return manager


# =============================================================================
# Task 7: Time travel
# =============================================================================


def append_data_and_time_travel(
    manager: IcebergTableManager,
    table_name: str,
    new_df: pl.DataFrame,
) -> dict[str, Any]:
    """Append data and demonstrate time travel.

    After appending, we can still query the original data
    by specifying the first snapshot ID.

    Args:
        manager: Iceberg table manager.
        table_name: Name of the table.
        new_df: New data to append.

    Returns:
        Dictionary with:
        - current_count: Rows in current version
        - historical_count: Rows in first snapshot
        - first_snapshot_id: ID of original snapshot
    """
    # Get first snapshot ID before changes
    snapshots = manager.list_snapshots(table_name)
    first_snapshot_id = snapshots[0].snapshot_id

    # Append new data
    manager.append(table_name, new_df)

    # Read current version
    current_df = manager.read(table_name)

    # Read historical version (time travel)
    historical_df = manager.read_as_of(table_name, snapshot_id=first_snapshot_id)

    return {
        "current_count": len(current_df),
        "historical_count": len(historical_df),
        "first_snapshot_id": first_snapshot_id,
    }


# =============================================================================
# Task 8: Schema evolution
# =============================================================================


def evolve_table_schema(
    manager: IcebergTableManager,
    table_name: str,
    column_name: str,
    column_type: str,
) -> SchemaEvolution:
    """Add a new column to a table.

    Schema evolution in Iceberg is a metadata operation - no data
    files are rewritten. Existing rows get NULL for the new column.

    Args:
        manager: Iceberg table manager.
        table_name: Name of the table.
        column_name: Name of new column.
        column_type: Type (string, long, double, boolean, timestamp).

    Returns:
        SchemaEvolution record with before/after schemas.
    """
    return manager.add_column(table_name, column_name, column_type)


# =============================================================================
# Demo
# =============================================================================


def main() -> None:
    """Run a demo of the versioning features."""
    import tempfile
    from datetime import datetime

    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir = Path(tmpdir)

        print("=" * 60)
        print("Lab 1.5 - Versioning & Time Travel Demo")
        print("=" * 60)

        # Create sample data
        data_dir = tmpdir / "data" / "orders"
        data_dir.mkdir(parents=True)

        orders_v1 = pl.DataFrame({
            "order_id": [f"ORD-{i:08d}" for i in range(100)],
            "customer_id": [f"CUST-{i % 10:08d}" for i in range(100)],
            "amount": [100.0 + i * 10 for i in range(100)],
            "status": ["pending"] * 50 + ["shipped"] * 50,
        })
        orders_v1.write_parquet(data_dir / "week1.parquet")

        # Task 1: Setup store
        print("\n[Task 1] Setting up content-addressed store...")
        store = setup_store(tmpdir / ".aide-store")
        print(f"  Store created at: {store.root}")

        # Task 2: First snapshot
        print("\n[Task 2] Creating first snapshot...")
        v1 = snapshot_dataset(store, tmpdir / "data", "Initial orders")
        print(f"  Snapshot v1: {v1[:12]}...")

        # Task 3: Add new data
        print("\n[Task 3] Adding new data...")
        add_new_data(tmpdir / "data")
        v2 = snapshot_dataset(store, tmpdir / "data", "Added week 2 orders")
        print(f"  Snapshot v2: {v2[:12]}...")

        # Task 4: Diff versions
        print("\n[Task 4] Comparing versions...")
        changes = compare_versions(store, v1, v2)
        for change in changes:
            print(f"  {change}")

        # Task 5: Checkout old version
        print("\n[Task 5] Restoring v1...")
        checkout_version(store, v1, tmpdir / "restored")
        restored_files = list((tmpdir / "restored").rglob("*.parquet"))
        print(f"  Restored {len(restored_files)} file(s)")

        # Task 6: Create Iceberg table
        print("\n[Task 6] Creating Iceberg table...")
        iceberg_df = pl.DataFrame({
            "id": list(range(100)),
            "name": [f"Item {i}" for i in range(100)],
            "price": [10.0 + i * 0.5 for i in range(100)],
            "created_at": [datetime(2024, 1, 1, 12, 0, 0)] * 100,
        })
        manager = create_iceberg_table(tmpdir / "warehouse", "products", iceberg_df)
        print(f"  Table 'products' created with {len(iceberg_df)} rows")

        # Task 7: Time travel
        print("\n[Task 7] Demonstrating time travel...")
        new_items = pl.DataFrame({
            "id": list(range(100, 150)),
            "name": [f"Item {i}" for i in range(100, 150)],
            "price": [50.0 + i * 0.5 for i in range(50)],
            "created_at": [datetime(2024, 1, 2, 12, 0, 0)] * 50,
        })
        result = append_data_and_time_travel(manager, "products", new_items)
        print(f"  Current rows: {result['current_count']}")
        print(f"  Historical rows (snapshot {result['first_snapshot_id']}): {result['historical_count']}")

        # Task 8: Schema evolution
        print("\n[Task 8] Evolving schema...")
        evolution = evolve_table_schema(manager, "products", "discount_pct", "double")
        print(f"  Changes: {evolution.changes}")
        print(f"  New columns: {list(evolution.new_schema.keys())}")

        print("\n" + "=" * 60)
        print("Demo complete!")
        print("=" * 60)


if __name__ == "__main__":
    main()
