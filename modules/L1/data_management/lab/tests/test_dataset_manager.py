"""Tests for Lab 1.1 - Dataset Management.

These tests verify that you can create leakage-free ML datasets
with proper documentation and version tracking.

Run: pytest modules/L1/data_management/lab/tests/ -v
"""

import json
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

import polars as pl
import pytest

from aide.data import DatasetCard, DatasetManifest, LeakageFreeSplitter


# Create test fixture for ticket data
@pytest.fixture
def ticket_data() -> pl.DataFrame:
    """Generate synthetic ticket data for testing."""
    # Create data with known structure for deterministic testing
    rows = []
    base_date = datetime(2023, 1, 1)

    # Create tickets for 20 customers, with 5 tickets each
    for cust_idx in range(20):
        customer_id = f"CUST-{cust_idx:08d}"

        # Each customer's tickets are spread over time
        for ticket_idx in range(5):
            days_offset = cust_idx * 7 + ticket_idx  # Spread temporally
            created_at = (base_date + timedelta(days=days_offset)).isoformat()

            rows.append(
                {
                    "id": f"TKT-{cust_idx:04d}-{ticket_idx:02d}",
                    "customer_id": customer_id,
                    "subject": f"Test ticket {ticket_idx}",
                    "body": "Test body content",
                    "labels": ["support"],
                    "status": "open",
                    "priority": "medium",
                    "created_at": created_at,
                    "updated_at": created_at,
                }
            )

    return pl.DataFrame(rows)


@pytest.fixture
def ticket_jsonl(ticket_data: pl.DataFrame, tmp_path: Path) -> Path:
    """Save ticket data to JSONL file."""
    jsonl_path = tmp_path / "tickets.jsonl"
    with open(jsonl_path, "w") as f:
        for row in ticket_data.to_dicts():
            f.write(json.dumps(row) + "\n")
    return jsonl_path


class TestLoadTickets:
    """Test Task 1: Loading ticket data."""

    def test_load_tickets(self, ticket_jsonl: Path) -> None:
        """Test that tickets are loaded correctly from JSONL.

        Points: 10
        """
        from modules.L1.data_management.lab.dataset_manager import load_tickets

        df = load_tickets(ticket_jsonl)

        # Check it's a DataFrame
        assert isinstance(df, pl.DataFrame), "Should return a Polars DataFrame"

        # Check row count (20 customers * 5 tickets)
        assert len(df) == 100, f"Expected 100 rows, got {len(df)}"

        # Check required columns exist
        required_cols = ["id", "customer_id", "subject", "created_at"]
        for col in required_cols:
            assert col in df.columns, f"Missing column: {col}"


class TestDatasetCard:
    """Test Task 2: Creating dataset cards."""

    def test_dataset_card_complete(self) -> None:
        """Test that DatasetCard has all required fields.

        Points: 15
        """
        from modules.L1.data_management.lab.dataset_manager import create_ticket_card

        card = create_ticket_card()

        # Check it's a DatasetCard
        assert isinstance(card, DatasetCard), "Should return a DatasetCard"

        # Check required fields are non-empty
        assert card.title, "Card must have a title"
        assert card.description, "Card must have a description"
        assert card.source, "Card must have a source"

        # Check limitations (at least 3)
        assert len(card.known_limitations) >= 3, (
            f"Card must have at least 3 known_limitations, got {len(card.known_limitations)}"
        )

        # Check intended use
        assert card.intended_use, "Card must specify intended_use"
        assert card.not_suitable_for, "Card must specify not_suitable_for"


class TestLeakageFree:
    """Test Task 3: Splitting without leakage."""

    def test_no_group_leakage(self, ticket_data: pl.DataFrame) -> None:
        """Test that no customer appears in multiple splits.

        Points: 25
        """
        from modules.L1.data_management.lab.dataset_manager import split_without_leakage

        splits, splitter = split_without_leakage(ticket_data)

        # Check all three splits exist
        assert "train" in splits, "Missing train split"
        assert "val" in splits, "Missing val split"
        assert "test" in splits, "Missing test split"

        # Validate no leakage
        leakage_result = splitter.validate_no_leakage(splits, "customer_id")
        assert leakage_result["valid"], (
            f"Group leakage detected! Leaked customers: {leakage_result['leaked_groups']}"
        )

        # Check split sizes are reasonable (not all in one split)
        total_rows = sum(len(s) for s in splits.values())
        assert total_rows == len(ticket_data), "Splits should contain all rows"

        for name, split_df in splits.items():
            assert len(split_df) > 0, f"{name} split should not be empty"


class TestTemporalOrder:
    """Test Task 4: Temporal ordering validation."""

    def test_temporal_order(self, ticket_data: pl.DataFrame) -> None:
        """Test that splits are temporally ordered: train < val < test.

        Points: 15
        """
        from modules.L1.data_management.lab.dataset_manager import (
            split_without_leakage,
            validate_splits,
        )

        splits, splitter = split_without_leakage(ticket_data)
        validation = validate_splits(splitter, splits)

        # Check temporal validation exists
        assert "temporal" in validation, "Should include temporal validation"

        temporal_result = validation["temporal"]
        assert temporal_result["valid"], (
            f"Temporal order violated: {temporal_result.get('violations', [])}"
        )

        # Also check group validation is included
        assert "group" in validation, "Should include group validation"
        assert validation["group"]["valid"], "Group validation should pass"


class TestManifest:
    """Test Task 5: Creating the manifest."""

    def test_manifest_complete(self, ticket_data: pl.DataFrame, tmp_path: Path) -> None:
        """Test that manifest has all required fields.

        Points: 20
        """
        from modules.L1.data_management.lab.dataset_manager import create_ticket_dataset

        output_dir = tmp_path / "output"
        manifest = create_ticket_dataset(ticket_data, output_dir)

        # Check it's a DatasetManifest
        assert isinstance(manifest, DatasetManifest), "Should return a DatasetManifest"

        # Check required fields
        assert manifest.name, "Manifest must have a name"
        assert manifest.version, "Manifest must have a version"
        assert manifest.source_hash, "Manifest must have a source_hash"
        assert manifest.schema, "Manifest must have a schema"
        assert manifest.splits, "Manifest must have splits"
        assert manifest.card, "Manifest must have a card"

        # Check authoritative source is set
        assert manifest.authoritative_source == "crm.support_tickets", (
            f"Expected authoritative_source='crm.support_tickets', "
            f"got '{manifest.authoritative_source}'"
        )

        # Check splits have content hashes
        for name, split_info in manifest.splits.items():
            assert split_info.content_hash, f"{name} split missing content_hash"
            assert split_info.num_rows > 0, f"{name} split has no rows"

        # Check output files were created
        assert (output_dir / "train.parquet").exists(), "train.parquet not saved"
        assert (output_dir / "val.parquet").exists(), "val.parquet not saved"
        assert (output_dir / "test.parquet").exists(), "test.parquet not saved"


class TestPersistence:
    """Test Task 6: Save and reload."""

    def test_manifest_persistence(
        self, ticket_data: pl.DataFrame, tmp_path: Path
    ) -> None:
        """Test that manifest can be saved and reloaded with identical content.

        Points: 15
        """
        from modules.L1.data_management.lab.dataset_manager import (
            create_ticket_dataset,
            save_and_reload_manifest,
        )

        output_dir = tmp_path / "output"
        manifest = create_ticket_dataset(ticket_data, output_dir)

        manifest_path = output_dir / "test_manifest.json"
        loaded = save_and_reload_manifest(manifest, manifest_path)

        # Check it's a DatasetManifest
        assert isinstance(loaded, DatasetManifest), "Should return a DatasetManifest"

        # Check key fields match
        assert loaded.name == manifest.name, "Name mismatch after reload"
        assert loaded.version == manifest.version, "Version mismatch after reload"
        assert loaded.source_hash == manifest.source_hash, "Source hash mismatch"
        assert loaded.authoritative_source == manifest.authoritative_source

        # Check splits match
        assert set(loaded.splits.keys()) == set(manifest.splits.keys())
        for name in manifest.splits:
            assert loaded.splits[name].content_hash == manifest.splits[name].content_hash, (
                f"{name} split hash mismatch"
            )
            assert loaded.splits[name].num_rows == manifest.splits[name].num_rows
