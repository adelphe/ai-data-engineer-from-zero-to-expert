"""Solution: Dataset manager for Northpeak ticket classification.

This solution demonstrates how to create leakage-free ML datasets
with proper documentation and version tracking.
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

    Args:
        path: Path to the tickets.jsonl file.

    Returns:
        Polars DataFrame with ticket data.
    """
    return pl.read_ndjson(path)


def create_ticket_card() -> DatasetCard:
    """Create a DatasetCard for the ticket classification dataset.

    Returns:
        A complete DatasetCard instance.
    """
    return DatasetCard(
        title="Northpeak Support Ticket Classification Dataset",
        description=(
            "Support tickets from Northpeak Outfitters customers, "
            "labeled by category for multi-class classification. "
            "Tickets include subject, body text, customer info, and status."
        ),
        source="Northpeak CRM system (Zendesk)",
        collection_method="Automated daily export via Zendesk API",
        date_range="2023-01-01 to 2024-06-30",
        known_limitations=[
            "Phone-based tickets are excluded (no transcript available)",
            "Labels were assigned by support agents and may contain human error",
            "Seasonal patterns in outdoor retail may affect model generalization",
            "B2B tickets are underrepresented (< 5% of total)",
        ],
        intended_use="Training and evaluating ticket routing classifiers",
        not_suitable_for=(
            "Sentiment analysis (no sentiment labels), "
            "response generation (no response text included)"
        ),
        contact="data-team@northpeak.example",
        license="Internal use only - do not distribute",
    )


def split_without_leakage(
    df: pl.DataFrame,
) -> tuple[dict[str, pl.DataFrame], LeakageFreeSplitter]:
    """Split the DataFrame without group or temporal leakage.

    Args:
        df: Ticket DataFrame with customer_id and created_at columns.

    Returns:
        Tuple of (splits dict, splitter instance for validation).
    """
    splitter = LeakageFreeSplitter()

    splits = splitter.split(
        df,
        group_col="customer_id",
        time_col="created_at",
        ratios=(0.7, 0.15, 0.15),
    )

    return splits, splitter


def validate_splits(
    splitter: LeakageFreeSplitter,
    splits: dict[str, pl.DataFrame],
) -> dict[str, dict]:
    """Validate that splits have no leakage.

    Args:
        splitter: The LeakageFreeSplitter instance used.
        splits: Dictionary of split DataFrames.

    Returns:
        Dictionary with 'group' and 'temporal' validation results.
    """
    group_validation = splitter.validate_no_leakage(splits, "customer_id")
    temporal_validation = splitter.validate_temporal_order(splits, "created_at")

    return {
        "group": group_validation,
        "temporal": temporal_validation,
    }


def create_ticket_dataset(
    tickets_df: pl.DataFrame,
    output_dir: Path,
    version: str = "1.0.0",
) -> DatasetManifest:
    """Create a complete, managed ticket classification dataset.

    Args:
        tickets_df: DataFrame with support tickets.
        output_dir: Where to save the dataset.
        version: Dataset version string.

    Returns:
        DatasetManifest describing the created dataset.
    """
    # Create the card
    card = create_ticket_card()

    # Split without leakage
    splits, splitter = split_without_leakage(tickets_df)

    # Validate splits
    validation = validate_splits(splitter, splits)

    if not validation["group"]["valid"]:
        raise ValueError(
            f"Group leakage detected: {validation['group']['leaked_groups']}"
        )

    if not validation["temporal"]["valid"]:
        raise ValueError(
            f"Temporal order violated: {validation['temporal']['violations']}"
        )

    # Create manifest (also saves splits to Parquet)
    manifest = create_manifest(
        name="northpeak_tickets_classification",
        version=version,
        df=tickets_df,
        splits=splits,
        card=card,
        output_dir=output_dir,
        authoritative_source="crm.support_tickets",
    )

    return manifest


def save_and_reload_manifest(
    manifest: DatasetManifest,
    path: Path,
) -> DatasetManifest:
    """Save a manifest and reload it to verify persistence.

    Args:
        manifest: The manifest to save.
        path: Path to save the manifest JSON.

    Returns:
        The reloaded manifest.
    """
    manifest.save(path)
    return DatasetManifest.load(path)


def main():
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
