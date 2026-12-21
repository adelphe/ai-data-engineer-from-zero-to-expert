"""Lab 1.5 - Versioning & Time Travel.

Build the versioning infrastructure for Northpeak's ML platform.

Your tasks:
1. Set up a content-addressed store
2. Snapshot a dataset
3. Add new data and create a second snapshot
4. Compare versions with diff
5. Checkout an old version
6. Create an Iceberg table
7. Demonstrate time travel
8. Evolve the schema

Run your solution:
    python modules/L1/versioning/lab/versioner.py

Run tests:
    pytest modules/L1/versioning/lab/tests/ -v
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import polars as pl

from aide.lakehouse import IcebergTableManager, SchemaEvolution
from aide.version import Change, ContentAddressedStore


# =============================================================================
# Task 1: Set up content-addressed store (10 points)
# =============================================================================


def setup_store(store_path: Path) -> ContentAddressedStore:
    """Create a content-addressed store.

    The store provides hash-based versioning for data directories.
    It creates the necessary directories (objects/, snapshots/) automatically.

    Args:
        store_path: Path to store root directory.

    Returns:
        Initialized ContentAddressedStore.

    Example:
        >>> store = setup_store(Path(".aide-store"))
        >>> store.root
        Path('.aide-store')
    """
    # TODO: Create and return a ContentAddressedStore at store_path
    # test_setup_store checks this
    raise NotImplementedError("Task 1: Create a ContentAddressedStore")


# =============================================================================
# Task 2: Snapshot a data directory (15 points)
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
        Snapshot ID (SHA-256 hash, 64 character hex string).

    Example:
        >>> store = setup_store(Path(".aide-store"))
        >>> snapshot_id = snapshot_dataset(store, Path("data/"), "Initial version")
        >>> len(snapshot_id)
        64
    """
    # TODO: Call store.snapshot() with the data_path and message
    # TODO: Return the snapshot ID
    # test_snapshot_data checks this
    raise NotImplementedError("Task 2: Create a snapshot of the data directory")


# =============================================================================
# Task 3: Add new data (10 points)
# =============================================================================


def add_new_data(data_path: Path) -> None:
    """Add a new data file to the data directory.

    This simulates the typical workflow where new data arrives
    and needs to be added to an existing dataset.

    Creates a new Parquet file with 50 orders (IDs 100-149).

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

    # TODO: Save the new_orders DataFrame to orders_dir / "week2.parquet"
    # test_second_snapshot checks this
    raise NotImplementedError("Task 3: Save the new orders to a Parquet file")


# =============================================================================
# Task 4: Compare versions (15 points)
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

    Example:
        >>> changes = compare_versions(store, v1, v2)
        >>> for c in changes:
        ...     print(c)
        + orders/week2.parquet
    """
    # TODO: Call store.diff() with old_id and new_id
    # TODO: Return the list of Change objects
    # test_diff_versions checks this
    raise NotImplementedError("Task 4: Compare two snapshots using diff")


# =============================================================================
# Task 5: Checkout version (15 points)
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
    # TODO: Call store.checkout() with snapshot_id and dest_path
    # test_checkout_version checks this
    raise NotImplementedError("Task 5: Checkout a snapshot to destination")


# =============================================================================
# Task 6: Create Iceberg table (10 points)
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

    Example:
        >>> manager = create_iceberg_table(Path("warehouse"), "orders", df)
        >>> manager.table_exists("orders")
        True
    """
    # TODO: Create an IcebergTableManager with the warehouse path
    # TODO: Create a table with the given name and DataFrame
    # TODO: Return the manager
    # test_create_iceberg_table checks this
    raise NotImplementedError("Task 6: Create an Iceberg table")


# =============================================================================
# Task 7: Time travel (15 points)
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
    # Step 1: Get the first snapshot ID before making changes
    # Hint: Use manager.list_snapshots() to get all snapshots
    # TODO: Get snapshots and store the first snapshot_id
    # test_time_travel checks this

    # Step 2: Append the new data
    # TODO: Use manager.append() to add new_df to the table

    # Step 3: Read current and historical versions
    # TODO: Use manager.read() for current data
    # TODO: Use manager.read_as_of() with the first snapshot ID for historical data

    # Step 4: Return the results
    # TODO: Return dict with current_count, historical_count, first_snapshot_id

    raise NotImplementedError("Task 7: Append data and time travel to original")


# =============================================================================
# Task 8: Schema evolution (10 points)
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

    Example:
        >>> evolution = evolve_table_schema(manager, "products", "discount", "double")
        >>> "discount" in evolution.new_schema
        True
    """
    # TODO: Use manager.add_column() to add the new column
    # TODO: Return the SchemaEvolution record
    # test_schema_evolution checks this
    raise NotImplementedError("Task 8: Add a column using schema evolution")


# =============================================================================
# Demo
# =============================================================================


def main() -> None:
    """Run a demo of the versioning features."""
    import tempfile
    from datetime import datetime

    # This demo shows how all the pieces work together.
    # You can run it after implementing all tasks.

    print("Lab 1.5 - Versioning & Time Travel")
    print("=" * 60)
    print("\nImplement the functions above, then run this demo!")
    print("Or run the tests: pytest modules/L1/versioning/lab/tests/ -v")


if __name__ == "__main__":
    main()
