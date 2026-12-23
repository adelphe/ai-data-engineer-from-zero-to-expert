"""Clean Training Set Pipeline - Starter Code.

This module contains the starter code for the G1 gate assessment.
Implement each function following the docstrings and TODO comments.

Each TODO references the test that validates it.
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

# Silence unused import warnings for starter code
__all_imports__ = [
    json,
    timedelta,
    NormalizationConfig,
    RedactionConfig,
    deduplicate_by_key,
    normalize_text,
    redact_dataframe,
    DatasetCard,
    LeakageFreeSplitter,
    aide_create_manifest,
    BusinessRuleCheck,
    FailAction,
    FreshnessCheck,
    VolumeCheck,
    ContentAddressedStore,
]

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
    """Ingest JSONL tickets with checkpoint-based resumption.

    Load tickets from a JSONL file. If a checkpoint exists, resume from
    the last processed line. Save checkpoint after successful ingestion.

    Args:
        source_path: Path to the JSONL file containing tickets.
        checkpoint_path: Path to store/load checkpoint state.

    Returns:
        IngestResult containing:
        - records: Number of records ingested
        - df: Polars DataFrame with ticket data
        - checkpoint: Updated checkpoint state

    Example:
        >>> result = ingest_tickets(Path("tickets.jsonl"), Path("checkpoint.json"))
        >>> print(f"Ingested {result.records} tickets")
    """
    # TODO: Implement this function
    # Test: test_ingest_tickets, test_ingest_resume
    #
    # Hints:
    # 1. Load existing checkpoint if checkpoint_path exists
    # 2. Determine start_line from checkpoint.last_position
    # 3. Read JSONL file line by line, skipping already processed lines
    # 4. Create DataFrame from records
    # 5. Save checkpoint with updated last_position
    raise NotImplementedError("Implement ingest_tickets")


# =============================================================================
# Task 2: Normalization
# =============================================================================


def normalize_tickets(df: pl.DataFrame) -> pl.DataFrame:
    """Normalize text fields in ticket data.

    Apply Unicode normalization (NFKC) and whitespace cleanup to
    text columns (subject and body).

    Args:
        df: DataFrame with ticket data.

    Returns:
        DataFrame with normalized text fields.

    Example:
        >>> df = pl.DataFrame({"subject": ["  Hello   World  "]})
        >>> result = normalize_tickets(df)
        >>> result["subject"][0]
        'Hello World'
    """
    # TODO: Implement this function
    # Test: test_normalize_text
    #
    # Hints:
    # 1. Create NormalizationConfig with unicode_form="NFKC", strip_whitespace=True
    # 2. Apply normalize_text to "subject" and "body" columns
    # 3. Handle null values gracefully (skip them)
    raise NotImplementedError("Implement normalize_tickets")


# =============================================================================
# Task 3: Deduplication
# =============================================================================


def deduplicate_tickets(df: pl.DataFrame) -> tuple[pl.DataFrame, int]:
    """Remove duplicate tickets by ID, keeping the most recent.

    When multiple tickets have the same ID, keep the one with the
    latest updated_at timestamp.

    Args:
        df: DataFrame with ticket data.

    Returns:
        Tuple of (deduplicated DataFrame, count of removed duplicates).

    Example:
        >>> df = pl.DataFrame({"id": ["A", "A", "B"], "updated_at": ["2024-01-01", "2024-01-02", "2024-01-01"]})
        >>> result, removed = deduplicate_tickets(df)
        >>> len(result)  # 2 (A and B, newer A kept)
        2
    """
    # TODO: Implement this function
    # Test: test_deduplicate
    #
    # Hints:
    # 1. Sort by updated_at descending to put newest first
    # 2. Use deduplicate_by_key with key_columns=["id"]
    # 3. Count removed = original_len - deduplicated_len
    raise NotImplementedError("Implement deduplicate_tickets")


# =============================================================================
# Task 4: PII Detection and Redaction
# =============================================================================


def redact_pii(df: pl.DataFrame) -> tuple[pl.DataFrame, dict]:
    """Detect and redact PII in ticket text fields.

    Scan subject and body columns for email addresses and phone numbers.
    Replace detected PII with [REDACTED].

    Args:
        df: DataFrame with ticket data.

    Returns:
        Tuple of (DataFrame with PII redacted, stats dictionary).
        Stats include: total_redactions, emails_found, phones_found.

    Example:
        >>> df = pl.DataFrame({"body": ["Contact me at test@example.com"]})
        >>> result, stats = redact_pii(df)
        >>> "[REDACTED]" in result["body"][0]
        True
    """
    # TODO: Implement this function
    # Test: test_pii_detection, test_pii_redaction
    #
    # Hints:
    # 1. Create RedactionConfig with replacement_format="[REDACTED]"
    # 2. Use redact_dataframe on ["body", "subject"] columns
    # 3. The function returns both the redacted df and counts
    raise NotImplementedError("Implement redact_pii")


# =============================================================================
# Task 5: Quality Gate
# =============================================================================


def create_quality_gate() -> QualityGate:
    """Create a quality gate for ticket data validation.

    The gate should check:
    - Freshness: data from last 2 years (730 days)
    - Volume: at least 100 tickets
    - Priority: must be one of ["low", "medium", "high", "urgent"]
    - Subject: must not be empty

    The gate should fail closed (block on failure).

    Returns:
        Configured QualityGate instance.

    Example:
        >>> gate = create_quality_gate()
        >>> result = gate.run(df)
        >>> if not result.passed:
        ...     print(f"Failed: {result.failed_checks}")
    """
    # TODO: Implement this function
    # Test: test_quality_gate_passes, test_quality_gate_blocks
    #
    # Hints:
    # 1. Create FreshnessCheck with max_age=timedelta(days=730), timestamp_col="created_at"
    # 2. Create VolumeCheck with min_rows=100
    # 3. Create BusinessRuleCheck for valid priority values
    # 4. Create BusinessRuleCheck for non-empty subject
    # 5. Return QualityGate with fail_action=FailAction.BLOCK
    raise NotImplementedError("Implement create_quality_gate")


# =============================================================================
# Task 6: Validation
# =============================================================================


def validate_tickets(df: pl.DataFrame) -> GateResult:
    """Run quality validation on ticket data.

    Uses the quality gate to validate data. Raises ValueError if
    validation fails.

    Args:
        df: DataFrame with ticket data.

    Returns:
        GateResult if validation passes.

    Raises:
        ValueError: If validation fails, with message describing failed checks.

    Example:
        >>> result = validate_tickets(clean_df)  # passes
        >>> validate_tickets(bad_df)  # raises ValueError
    """
    # TODO: Implement this function
    # Test: test_validation_passes, test_validation_fails
    #
    # Hints:
    # 1. Convert created_at to datetime if it's a string
    # 2. Create quality gate with create_quality_gate()
    # 3. Run gate on the dataframe
    # 4. If result.passed is False, raise ValueError with failed check names
    # 5. Return the result if passed
    raise NotImplementedError("Implement validate_tickets")


# =============================================================================
# Task 7: Leakage-Free Splitting
# =============================================================================


def split_tickets(df: pl.DataFrame) -> dict[str, pl.DataFrame]:
    """Split tickets into train/val/test without data leakage.

    Groups by customer_id to ensure no customer appears in multiple splits.
    Uses temporal ordering (created_at) for split assignment.

    Args:
        df: DataFrame with ticket data.

    Returns:
        Dictionary with 'train', 'val', 'test' DataFrames.

    Raises:
        ValueError: If leakage is detected after splitting.

    Example:
        >>> splits = split_tickets(df)
        >>> train, val, test = splits["train"], splits["val"], splits["test"]
    """
    # TODO: Implement this function
    # Test: test_split_ratios, test_no_leakage, test_temporal_order
    #
    # Hints:
    # 1. Convert created_at to datetime if it's a string
    # 2. Filter out rows with null customer_id
    # 3. Create LeakageFreeSplitter
    # 4. Split with group_col="customer_id", time_col="created_at", ratios=(0.7, 0.15, 0.15)
    # 5. Validate no leakage with splitter.validate_no_leakage()
    # 6. If validation fails, raise ValueError
    raise NotImplementedError("Implement split_tickets")


# =============================================================================
# Task 8: Versioning
# =============================================================================


def version_dataset(dataset_dir: Path, version_store_dir: Path) -> str:
    """Create a content-addressed snapshot of the dataset.

    Uses ContentAddressedStore to create an immutable snapshot of
    all files in the dataset directory.

    Args:
        dataset_dir: Directory containing dataset files.
        version_store_dir: Directory for the version store.

    Returns:
        Content hash (SHA-256) of the snapshot.

    Example:
        >>> hash = version_dataset(Path("data/processed"), Path("data/versions"))
        >>> print(f"Snapshot: {hash}")
    """
    # TODO: Implement this function
    # Test: test_version_snapshot, test_version_reproducible
    #
    # Hints:
    # 1. Create ContentAddressedStore with version_store_dir
    # 2. Call store.snapshot(dataset_dir)
    # 3. Return the snapshot hash
    raise NotImplementedError("Implement version_dataset")


# =============================================================================
# Task 9: Manifest Creation
# =============================================================================


def create_manifest(
    df: pl.DataFrame,
    splits: dict[str, pl.DataFrame],
    output_dir: Path,
    source_hash: str,
) -> DatasetManifest:
    """Create and save a dataset manifest with dataset card.

    Creates comprehensive documentation for the dataset including
    metadata, split information, and usage guidelines.

    Args:
        df: Original DataFrame (for schema and source hash).
        splits: Dictionary of train/val/test split DataFrames.
        output_dir: Directory to save splits and manifest.
        source_hash: Hash of the original source data.

    Returns:
        DatasetManifest instance.

    Example:
        >>> manifest = create_manifest(df, splits, Path("output"), "abc123")
        >>> print(manifest.card.title)
    """
    # TODO: Implement this function
    # Test: test_manifest_complete, test_dataset_card
    #
    # Hints:
    # 1. Create a DatasetCard with:
    #    - title: "Northpeak Support Ticket Classification Dataset"
    #    - description: Describe the dataset purpose
    #    - known_limitations: List at least one limitation
    # 2. Use aide_create_manifest to create the manifest
    # 3. Set authoritative_source to identify the data origin
    raise NotImplementedError("Implement create_manifest")


# =============================================================================
# Task 10: Full Pipeline
# =============================================================================


def run_pipeline(
    source_path: Path,
    output_dir: Path,
    checkpoint_dir: Path,
    version_store_dir: Path,
) -> PipelineResult:
    """Run the complete clean training set pipeline.

    Orchestrates all pipeline steps:
    1. Ingest tickets with checkpointing
    2. Normalize text fields
    3. Remove duplicates
    4. Detect and redact PII
    5. Validate with quality gate
    6. Split without leakage
    7. Version the dataset
    8. Create manifest and dataset card

    Args:
        source_path: Path to the messy JSONL source file.
        output_dir: Directory for the final dataset.
        checkpoint_dir: Directory for checkpoint files.
        version_store_dir: Directory for version store.

    Returns:
        PipelineResult with statistics from the pipeline run.

    Raises:
        ValueError: If quality validation fails.

    Example:
        >>> result = run_pipeline(
        ...     source_path=Path("data/raw/tickets.jsonl"),
        ...     output_dir=Path("data/processed"),
        ...     checkpoint_dir=Path("data/checkpoints"),
        ...     version_store_dir=Path("data/versions"),
        ... )
        >>> print(f"Ingested: {result.records_ingested}")
    """
    # TODO: Implement this function
    # Test: test_full_pipeline, test_pipeline_produces_valid_output
    #
    # Hints:
    # 1. Create all directories if they don't exist
    # 2. Call each function in order: ingest -> normalize -> dedupe -> pii -> validate -> split -> version -> manifest
    # 3. Save splits to output_dir as Parquet files
    # 4. Track all statistics for the PipelineResult
    # 5. Print progress messages for each step
    raise NotImplementedError("Implement run_pipeline")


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

    print("=== Clean Training Set Pipeline ===\n")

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

    print("\n=== Pipeline Complete ===")
    print(f"Records ingested: {result.records_ingested}")
    print(f"Duplicates removed: {result.duplicates_removed}")
    print(f"PII redactions: {result.pii_redactions}")
    print(f"Train size: {result.train_size}")
    print(f"Val size: {result.val_size}")
    print(f"Test size: {result.test_size}")
    print(f"Snapshot hash: {result.snapshot_hash}")
    print(f"Output: {output}")
