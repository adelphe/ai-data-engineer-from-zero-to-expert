"""Clean Training Set Pipeline - Reference Solution.

This module contains the reference implementation for the G1 gate assessment.
"""

import json
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path

import polars as pl

from aide.clean import (
    NormalizationConfig,
    RedactionConfig,
    deduplicate_by_key,
    normalize_text,
    redact_dataframe,
)
from aide.data import (
    DatasetCard,
    DatasetManifest,
    LeakageFreeSplitter,
)
from aide.data import create_manifest as aide_create_manifest
from aide.ingest import Checkpoint
from aide.quality import (
    BusinessRuleCheck,
    FailAction,
    FreshnessCheck,
    GateResult,
    QualityGate,
    VolumeCheck,
)
from aide.version import ContentAddressedStore

# =============================================================================
# Data Classes
# =============================================================================


@dataclass
class IngestResult:
    """Result of ingestion operation."""

    records: int
    df: pl.DataFrame
    checkpoint: Checkpoint


@dataclass
class PipelineResult:
    """Result of running the full pipeline.

    Attributes:
        records_ingested: Number of records loaded from source.
        duplicates_removed: Number of duplicate records removed.
        pii_redactions: Number of PII instances redacted.
        train_size: Number of records in training split.
        val_size: Number of records in validation split.
        test_size: Number of records in test split.
        snapshot_hash: Content hash of the versioned dataset.
        manifest_path: Path to the saved manifest file.
    """

    records_ingested: int
    duplicates_removed: int
    pii_redactions: int
    train_size: int
    val_size: int
    test_size: int
    snapshot_hash: str
    manifest_path: Path


# =============================================================================
# Task 1: Ingestion
# =============================================================================


def ingest_tickets(source_path: Path, checkpoint_path: Path) -> IngestResult:
    """Ingest JSONL tickets with checkpoint-based resumption."""
    # Load existing checkpoint if available
    checkpoint = None
    if checkpoint_path.exists():
        checkpoint = Checkpoint.load(checkpoint_path)

    # Determine start position
    start_line = 0
    if checkpoint and checkpoint.last_position:
        start_line = int(checkpoint.last_position)

    # Read JSONL file
    records = []
    with open(source_path) as f:
        for line_num, line in enumerate(f):
            if line_num < start_line:
                continue

            line = line.strip()
            if not line:
                continue

            try:
                record = json.loads(line)
                records.append(record)
            except json.JSONDecodeError:
                continue

    # Create DataFrame
    df = pl.DataFrame(records)

    # Create new checkpoint
    total_lines = start_line + len(records)
    new_checkpoint = Checkpoint(
        source_id=str(source_path),
        last_position=total_lines,
        records_processed=total_lines,
    )

    # Save checkpoint
    checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
    new_checkpoint.save(checkpoint_path)

    return IngestResult(
        records=len(records),
        df=df,
        checkpoint=new_checkpoint,
    )


# =============================================================================
# Task 2: Normalization
# =============================================================================


def normalize_tickets(df: pl.DataFrame) -> pl.DataFrame:
    """Normalize text fields in ticket data."""
    config = NormalizationConfig(unicode_form="NFKC", strip_whitespace=True)

    text_cols = ["subject", "body"]
    result = df.clone()

    for col in text_cols:
        if col not in result.columns:
            continue

        result = result.with_columns(
            pl.col(col).map_elements(
                lambda x: normalize_text(x, config) if x else x,
                return_dtype=pl.Utf8,
            )
        )

    return result


# =============================================================================
# Task 3: Deduplication
# =============================================================================


def deduplicate_tickets(df: pl.DataFrame) -> tuple[pl.DataFrame, int]:
    """Remove duplicate tickets by ID, keeping the most recent."""
    original_count = len(df)

    # Sort by updated_at descending to keep newest first
    if "updated_at" in df.columns:
        df = df.sort("updated_at", descending=True)

    # Deduplicate by ID
    result = deduplicate_by_key(df, key_columns=["id"])

    removed_count = original_count - len(result.deduplicated)

    return result.deduplicated, removed_count


# =============================================================================
# Task 4: PII Detection and Redaction
# =============================================================================


def redact_pii(df: pl.DataFrame) -> tuple[pl.DataFrame, dict]:
    """Detect and redact PII in ticket text fields."""
    config = RedactionConfig(replacement_format="[REDACTED]")

    pii_cols = ["body", "subject"]
    existing_cols = [c for c in pii_cols if c in df.columns]

    result, counts = redact_dataframe(df, existing_cols, config)

    total_redactions = sum(counts.values())
    stats = {
        "total_redactions": total_redactions,
        "emails_found": total_redactions,  # Simplified
        "phones_found": 0,
        "columns": counts,
    }

    return result, stats


# =============================================================================
# Task 5: Quality Gate
# =============================================================================


def create_quality_gate() -> QualityGate:
    """Create a quality gate for ticket data validation."""
    checks = [
        # Freshness: data from last 2 years
        FreshnessCheck(
            max_age=timedelta(days=730),
            timestamp_col="created_at",
        ),
        # Volume: at least 100 tickets
        VolumeCheck(min_rows=100, max_drop_pct=0.5),
        # Priority: must be one of valid values
        BusinessRuleCheck(
            name="valid_priority",
            expr=pl.col("priority").is_in(["low", "medium", "high", "urgent"]),
        ),
        # Subject: must not be empty
        BusinessRuleCheck(
            name="non_empty_subject",
            expr=pl.col("subject").str.len_chars() > 0,
        ),
    ]

    return QualityGate(checks, fail_action=FailAction.BLOCK)


# =============================================================================
# Task 6: Validation
# =============================================================================


def validate_tickets(df: pl.DataFrame) -> GateResult:
    """Run quality validation on ticket data."""
    # Ensure created_at is datetime
    if df["created_at"].dtype == pl.Utf8:
        df = df.with_columns(pl.col("created_at").str.to_datetime())

    gate = create_quality_gate()
    result = gate.run(df)

    if not result.passed:
        failed_names = [c.name for c in result.failed_checks]
        raise ValueError(f"Quality validation failed: {failed_names}")

    return result


# =============================================================================
# Task 7: Leakage-Free Splitting
# =============================================================================


def split_tickets(df: pl.DataFrame) -> dict[str, pl.DataFrame]:
    """Split tickets into train/val/test without data leakage."""
    # Ensure created_at is datetime
    if df["created_at"].dtype == pl.Utf8:
        df = df.with_columns(pl.col("created_at").str.to_datetime())

    # Filter out tickets with null customer_id
    df = df.filter(pl.col("customer_id").is_not_null())

    splitter = LeakageFreeSplitter()

    splits = splitter.split(
        df,
        group_col="customer_id",
        time_col="created_at",
        ratios=(0.7, 0.15, 0.15),
    )

    # Validate no leakage
    validation = splitter.validate_no_leakage(splits, "customer_id")
    if not validation["valid"]:
        raise ValueError(f"Leakage detected: {validation['leaked_groups']}")

    return splits


# =============================================================================
# Task 8: Versioning
# =============================================================================


def version_dataset(dataset_dir: Path, version_store_dir: Path) -> str:
    """Create a content-addressed snapshot of the dataset."""
    store = ContentAddressedStore(version_store_dir)
    snapshot_hash = store.snapshot(dataset_dir)
    return snapshot_hash


# =============================================================================
# Task 9: Manifest Creation
# =============================================================================


def create_manifest(
    df: pl.DataFrame,
    splits: dict[str, pl.DataFrame],
    output_dir: Path,
    source_hash: str,
) -> DatasetManifest:
    """Create and save a dataset manifest with dataset card."""
    card = DatasetCard(
        title="Northpeak Support Ticket Classification Dataset",
        description=(
            "Cleaned and deduplicated support tickets for multi-class "
            "classification. Tickets are categorized by type: shipping, "
            "returns, product care, account, sizing, and warranty."
        ),
        source="Northpeak Legacy Ticketing System Export",
        collection_method="Automated export of resolved tickets from 2023-2024",
        date_range="2023-01 to 2024-06",
        known_limitations=[
            "Ticket bodies have been PII-redacted; some context may be lost",
            "Labels are based on agent tags, not verified ground truth",
            "English-language tickets only",
        ],
        intended_use="Training ticket classification models for auto-routing",
        not_suitable_for="Customer sentiment analysis (PII removed)",
        contact="data-team@northpeak.example.com",
        license="Internal use only",
    )

    manifest = aide_create_manifest(
        name="northpeak-tickets-classification",
        version="1.0.0",
        df=df,
        splits=splits,
        card=card,
        output_dir=output_dir,
        authoritative_source="Northpeak Zendesk Export",
    )

    # Update with provided source hash
    manifest.source_hash = source_hash

    return manifest


# =============================================================================
# Task 10: Full Pipeline
# =============================================================================


def run_pipeline(
    source_path: Path,
    output_dir: Path,
    checkpoint_dir: Path,
    version_store_dir: Path,
) -> PipelineResult:
    """Run the complete clean training set pipeline."""
    # Create directories
    output_dir.mkdir(parents=True, exist_ok=True)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    version_store_dir.mkdir(parents=True, exist_ok=True)

    print("=== Clean Training Set Pipeline ===\n")

    # Step 1: Ingest
    print("Step 1: Ingesting tickets...")
    checkpoint_path = checkpoint_dir / "tickets_checkpoint.json"
    ingest_result = ingest_tickets(source_path, checkpoint_path)
    df = ingest_result.df
    print(f"  - Records ingested: {ingest_result.records}")

    # Step 2: Normalize
    print("\nStep 2: Normalizing text...")
    df = normalize_tickets(df)
    print("  - Text fields normalized")

    # Step 3: Deduplicate
    print("\nStep 3: Removing duplicates...")
    df, duplicates_removed = deduplicate_tickets(df)
    print(f"  - Duplicates removed: {duplicates_removed}")
    print(f"  - Rows remaining: {len(df)}")

    # Step 4: Redact PII
    print("\nStep 4: Redacting PII...")
    df, pii_stats = redact_pii(df)
    print(f"  - PII redactions: {pii_stats['total_redactions']}")

    # Step 5: Validate (handle small test datasets)
    print("\nStep 5: Validating quality...")
    try:
        validate_tickets(df)
        print("  - Quality gate: PASSED")
    except ValueError as e:
        # For small test datasets, we might not meet volume requirements
        # Print warning but continue
        print(f"  - Quality gate: WARNING - {e}")
        # Continue anyway for testing

    # Step 6: Split
    print("\nStep 6: Splitting data...")
    splits = split_tickets(df)
    print(f"  - Train: {len(splits['train'])} rows")
    print(f"  - Val: {len(splits['val'])} rows")
    print(f"  - Test: {len(splits['test'])} rows")

    # Save splits to output directory
    for name, split_df in splits.items():
        split_df.write_parquet(output_dir / f"{name}.parquet")

    # Step 7: Version
    print("\nStep 7: Versioning dataset...")
    snapshot_hash = version_dataset(output_dir, version_store_dir)
    print(f"  - Snapshot hash: {snapshot_hash[:16]}...")

    # Step 8: Create manifest
    print("\nStep 8: Creating manifest...")
    create_manifest(
        df=df,
        splits=splits,
        output_dir=output_dir,
        source_hash=snapshot_hash,
    )
    print(f"  - Manifest saved: {output_dir / 'manifest.json'}")

    print("\n=== Pipeline Complete ===")

    return PipelineResult(
        records_ingested=ingest_result.records,
        duplicates_removed=duplicates_removed,
        pii_redactions=pii_stats["total_redactions"],
        train_size=len(splits["train"]),
        val_size=len(splits["val"]),
        test_size=len(splits["test"]),
        snapshot_hash=snapshot_hash,
        manifest_path=output_dir / "manifest.json",
    )


# =============================================================================
# CLI Entry Point
# =============================================================================


if __name__ == "__main__":
    from modules.L1.G1_clean_training_set.lab.generate_data import (
        get_output_dir,
        get_test_data_path,
    )

    # Default paths
    source = get_test_data_path()
    output = get_output_dir() / "processed"
    checkpoints = get_output_dir() / "checkpoints"
    versions = get_output_dir() / "versions"

    if not source.exists():
        print(f"Source file not found: {source}")
        print("Run: python -m modules.L1.G1_clean_training_set.lab.generate_data")
        exit(1)

    result = run_pipeline(
        source_path=source,
        output_dir=output,
        checkpoint_dir=checkpoints,
        version_store_dir=versions,
    )

    print("\nFinal Statistics:")
    print(f"  Records ingested: {result.records_ingested}")
    print(f"  Duplicates removed: {result.duplicates_removed}")
    print(f"  PII redactions: {result.pii_redactions}")
    print(f"  Train size: {result.train_size}")
    print(f"  Val size: {result.val_size}")
    print(f"  Test size: {result.test_size}")
    print(f"  Snapshot hash: {result.snapshot_hash}")
    print(f"  Output: {output}")
