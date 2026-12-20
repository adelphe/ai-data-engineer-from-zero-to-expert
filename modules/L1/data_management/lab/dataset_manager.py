"""Dataset manager for Northpeak ticket classification.

Complete the TODOs to pass the tests.
"""

from pathlib import Path

import polars as pl

from aide.data import (
    DatasetCard,
    DatasetManifest,
    LeakageFreeSplitter,
    create_manifest,
)


def load_tickets(path: Path) -> pl.DataFrame:
    """Load tickets from a JSONL file.

    # TODO: Use pl.read_ndjson to load the file
    # test_load_tickets checks this
    """
    _ = path
    raise NotImplementedError("TODO: Implement load_tickets")


def create_ticket_card() -> DatasetCard:
    """Create a DatasetCard for the ticket classification dataset.

    # TODO: Create DatasetCard with all required fields
    # test_dataset_card_complete checks this
    """
    _ = DatasetCard
    raise NotImplementedError("TODO: Implement create_ticket_card")


def split_without_leakage(
    df: pl.DataFrame,
) -> tuple[dict[str, pl.DataFrame], LeakageFreeSplitter]:
    """Split the DataFrame without group or temporal leakage.

    # TODO: Use LeakageFreeSplitter with group_col="customer_id", time_col="created_at"
    # test_no_group_leakage checks this
    """
    _ = (df, LeakageFreeSplitter)
    raise NotImplementedError("TODO: Implement split_without_leakage")


def validate_splits(
    splitter: LeakageFreeSplitter,
    splits: dict[str, pl.DataFrame],
) -> dict[str, dict]:
    """Validate that splits have no leakage.

    # TODO: Call validate_no_leakage and validate_temporal_order
    # test_temporal_order checks this
    """
    _ = (splitter, splits)
    raise NotImplementedError("TODO: Implement validate_splits")


def create_ticket_dataset(
    tickets_df: pl.DataFrame,
    output_dir: Path,
    version: str = "1.0.0",
) -> DatasetManifest:
    """Create a complete, managed ticket classification dataset.

    # TODO: Create card, split data, validate, and create manifest
    # test_manifest_complete checks this
    """
    _ = (tickets_df, output_dir, version, create_manifest)
    raise NotImplementedError("TODO: Implement create_ticket_dataset")


def save_and_reload_manifest(
    manifest: DatasetManifest,
    path: Path,
) -> DatasetManifest:
    """Save a manifest and reload it to verify persistence.

    # TODO: Use manifest.save() and DatasetManifest.load()
    # test_manifest_persistence checks this
    """
    _ = (manifest, path, DatasetManifest)
    raise NotImplementedError("TODO: Implement save_and_reload_manifest")


def main() -> None:
    """Main entry point."""
    # Paths
    data_dir = Path(__file__).parent.parent.parent / "data"
    tickets_path = data_dir / "tickets.jsonl"
    output_dir = data_dir / "gold" / "tickets_v1"

    # Check if data exists
    if not tickets_path.exists():
        print(f"Data not found at {tickets_path}")
        print("Run: python modules/L1/data_management/lab/generate_data.py")
        return

    # Load data
    tickets = load_tickets(tickets_path)
    print(f"Loaded {len(tickets)} tickets")

    # Create managed dataset
    manifest = create_ticket_dataset(tickets, output_dir)

    print(f"Created dataset: {manifest.name} v{manifest.version}")
    print(f"Splits: {list(manifest.splits.keys())}")
    for name, info in manifest.splits.items():
        print(f"  {name}: {info.num_rows} rows")
    print(f"Total rows: {manifest.total_rows()}")
    print(f"Authoritative source: {manifest.authoritative_source}")

    # Verify persistence
    manifest_path = output_dir / "manifest.json"
    loaded = save_and_reload_manifest(manifest, manifest_path)
    assert loaded.source_hash == manifest.source_hash, "Hash mismatch!"
    print("Manifest persistence verified")


if __name__ == "__main__":
    main()
