"""Tests for Lab 1.5 - Versioning & Time Travel.

These tests verify that you can version data with content-addressed storage
and perform time travel queries with Iceberg.

Run: pytest modules/L1/versioning/lab/tests/ -v
"""

from __future__ import annotations

import tempfile
from datetime import datetime
from pathlib import Path

import polars as pl
import pytest

from aide.lakehouse import IcebergTableManager, SchemaEvolution, TableSnapshot
from aide.version import Change, ChangeType, ContentAddressedStore


# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture
def tmp_store(tmp_path: Path) -> ContentAddressedStore:
    """Create a temporary content-addressed store."""
    return ContentAddressedStore(root=tmp_path / ".aide-store")


@pytest.fixture
def sample_data(tmp_path: Path) -> Path:
    """Create sample data directory with Parquet files."""
    data_dir = tmp_path / "data" / "orders"
    data_dir.mkdir(parents=True)

    # Create sample orders
    orders = pl.DataFrame({
        "order_id": [f"ORD-{i:08d}" for i in range(100)],
        "customer_id": [f"CUST-{i % 10:08d}" for i in range(100)],
        "amount": [100.0 + i * 10 for i in range(100)],
        "status": ["pending"] * 50 + ["shipped"] * 50,
    })

    orders.write_parquet(data_dir / "week1.parquet")
    return tmp_path / "data"


@pytest.fixture
def sample_df() -> pl.DataFrame:
    """Create a sample DataFrame for Iceberg tests."""
    return pl.DataFrame({
        "id": list(range(100)),
        "name": [f"Item {i}" for i in range(100)],
        "price": [10.0 + i * 0.5 for i in range(100)],
        "created_at": [datetime(2024, 1, 1, 12, 0, 0)] * 100,
    })


# =============================================================================
# Test Task 1: Setup Store
# =============================================================================


class TestSetupStore:
    """Test Task 1: Set up content-addressed store."""

    def test_setup_store(self, tmp_path: Path) -> None:
        """Test that store directories are created correctly.

        Points: 10
        """
        from modules.L1.versioning.lab.versioner import setup_store

        store_path = tmp_path / ".aide-store"
        store = setup_store(store_path)

        # Check it's a ContentAddressedStore
        assert isinstance(store, ContentAddressedStore)

        # Check directories exist
        assert (store_path / "objects").exists()
        assert (store_path / "snapshots").exists()


# =============================================================================
# Test Task 2: First Snapshot
# =============================================================================


class TestSnapshotData:
    """Test Task 2: Snapshot a data directory."""

    def test_snapshot_data(
        self, tmp_store: ContentAddressedStore, sample_data: Path
    ) -> None:
        """Test that snapshot captures all files correctly.

        Points: 15
        """
        from modules.L1.versioning.lab.versioner import snapshot_dataset

        snapshot_id = snapshot_dataset(
            tmp_store,
            sample_data,
            message="Initial version",
        )

        # Check snapshot ID is returned
        assert isinstance(snapshot_id, str)
        assert len(snapshot_id) == 64  # SHA-256 hex length

        # Check snapshot can be loaded
        snapshot = tmp_store.get_snapshot(snapshot_id)
        assert snapshot.message == "Initial version"
        assert len(snapshot.files) > 0

        # Check files are captured
        file_paths = [f.path for f in snapshot.files]
        assert any("week1.parquet" in p for p in file_paths)


# =============================================================================
# Test Task 3: Second Snapshot
# =============================================================================


class TestSecondSnapshot:
    """Test Task 3: Modify data and create second snapshot."""

    def test_second_snapshot(
        self, tmp_store: ContentAddressedStore, sample_data: Path
    ) -> None:
        """Test creating a second snapshot with new data.

        Points: 10
        """
        from modules.L1.versioning.lab.versioner import (
            add_new_data,
            snapshot_dataset,
        )

        # First snapshot
        v1 = snapshot_dataset(tmp_store, sample_data, "Version 1")

        # Add new data
        add_new_data(sample_data)

        # Second snapshot
        v2 = snapshot_dataset(tmp_store, sample_data, "Version 2")

        # Check both snapshots exist and are different
        assert v1 != v2

        # Check both can be loaded
        snap1 = tmp_store.get_snapshot(v1)
        snap2 = tmp_store.get_snapshot(v2)

        assert snap1.message == "Version 1"
        assert snap2.message == "Version 2"

        # Second snapshot should have more files
        assert len(snap2.files) > len(snap1.files)


# =============================================================================
# Test Task 4: Diff Versions
# =============================================================================


class TestDiffVersions:
    """Test Task 4: Compare two versions with diff."""

    def test_diff_versions(
        self, tmp_store: ContentAddressedStore, sample_data: Path
    ) -> None:
        """Test that diff correctly identifies changes.

        Points: 15
        """
        from modules.L1.versioning.lab.versioner import (
            add_new_data,
            compare_versions,
            snapshot_dataset,
        )

        # Create version 1
        v1 = snapshot_dataset(tmp_store, sample_data, "Version 1")

        # Add new data (creates a new file)
        add_new_data(sample_data)

        # Create version 2
        v2 = snapshot_dataset(tmp_store, sample_data, "Version 2")

        # Compare versions
        changes = compare_versions(tmp_store, v1, v2)

        # Check changes are returned
        assert isinstance(changes, list)
        assert len(changes) > 0

        # Check change types
        assert all(isinstance(c, Change) for c in changes)

        # Should have an ADDED change for the new file
        added_changes = [c for c in changes if c.change_type == ChangeType.ADDED]
        assert len(added_changes) >= 1


# =============================================================================
# Test Task 5: Checkout Version
# =============================================================================


class TestCheckoutVersion:
    """Test Task 5: Checkout an old version."""

    def test_checkout_version(
        self, tmp_store: ContentAddressedStore, sample_data: Path, tmp_path: Path
    ) -> None:
        """Test that checkout restores exact data.

        Points: 15
        """
        from modules.L1.versioning.lab.versioner import (
            checkout_version,
            snapshot_dataset,
        )

        # Create snapshot
        v1 = snapshot_dataset(tmp_store, sample_data, "Version 1")

        # Checkout to a different directory
        restore_path = tmp_path / "restored"
        checkout_version(tmp_store, v1, restore_path)

        # Check restored directory exists
        assert restore_path.exists()

        # Check files were restored
        restored_files = list(restore_path.rglob("*.parquet"))
        assert len(restored_files) > 0

        # Verify content by reading the parquet file
        original_df = pl.read_parquet(sample_data / "orders" / "week1.parquet")
        restored_df = pl.read_parquet(restore_path / "orders" / "week1.parquet")

        assert len(original_df) == len(restored_df)
        assert original_df.columns == restored_df.columns


# =============================================================================
# Test Task 6: Create Iceberg Table
# =============================================================================


class TestCreateIcebergTable:
    """Test Task 6: Create an Iceberg table."""

    def test_create_iceberg_table(
        self, tmp_path: Path, sample_df: pl.DataFrame
    ) -> None:
        """Test that Iceberg table is created and readable.

        Points: 10
        """
        from modules.L1.versioning.lab.versioner import create_iceberg_table

        warehouse = tmp_path / "warehouse"
        manager = create_iceberg_table(warehouse, "test_orders", sample_df)

        # Check it's an IcebergTableManager
        assert isinstance(manager, IcebergTableManager)

        # Check table exists
        assert manager.table_exists("test_orders")

        # Read back and verify row count
        read_df = manager.read("test_orders")
        assert len(read_df) == len(sample_df)


# =============================================================================
# Test Task 7: Time Travel
# =============================================================================


class TestTimeTravel:
    """Test Task 7: Time travel query."""

    def test_time_travel(self, tmp_path: Path, sample_df: pl.DataFrame) -> None:
        """Test that time travel returns historical data.

        Points: 15
        """
        from modules.L1.versioning.lab.versioner import (
            append_data_and_time_travel,
            create_iceberg_table,
        )

        warehouse = tmp_path / "warehouse"
        manager = create_iceberg_table(warehouse, "orders", sample_df)

        # Create additional data
        new_df = pl.DataFrame({
            "id": list(range(100, 150)),
            "name": [f"Item {i}" for i in range(100, 150)],
            "price": [50.0 + i * 0.5 for i in range(100, 150)],
            "created_at": [datetime(2024, 1, 2, 12, 0, 0)] * 50,
        })

        # Append and time travel back
        result = append_data_and_time_travel(manager, "orders", new_df)

        # Check result structure
        assert "current_count" in result
        assert "historical_count" in result
        assert "first_snapshot_id" in result

        # Current should have more rows than historical
        assert result["current_count"] == len(sample_df) + len(new_df)
        assert result["historical_count"] == len(sample_df)


# =============================================================================
# Test Task 8: Schema Evolution
# =============================================================================


class TestSchemaEvolution:
    """Test Task 8: Schema evolution."""

    def test_schema_evolution(self, tmp_path: Path, sample_df: pl.DataFrame) -> None:
        """Test that schema evolution adds column.

        Points: 10
        """
        from modules.L1.versioning.lab.versioner import (
            create_iceberg_table,
            evolve_table_schema,
        )

        warehouse = tmp_path / "warehouse"
        manager = create_iceberg_table(warehouse, "products", sample_df)

        # Evolve schema
        evolution = evolve_table_schema(
            manager,
            "products",
            column_name="discount_pct",
            column_type="double",
        )

        # Check it's a SchemaEvolution
        assert isinstance(evolution, SchemaEvolution)

        # Check new column is in schema
        assert "discount_pct" in evolution.new_schema
        assert "discount_pct" not in evolution.old_schema

        # Verify by reading schema
        current_schema = manager.get_schema("products")
        assert "discount_pct" in current_schema
