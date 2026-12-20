"""Data cleaning pipeline for Northpeak tickets.

Complete the TODOs to pass the tests.
"""

from dataclasses import dataclass
from typing import Any

import polars as pl

from aide.clean import (
    DedupResult,
    NormalizationConfig,
    PIIType,
    RedactionConfig,
    deduplicate_by_key,
    deduplicate_exact,
    detect_pii,
    normalize_text,
    redact_dataframe,
)


@dataclass
class CleaningReport:
    """Report from cleaning pipeline."""

    original_rows: int
    final_rows: int
    duplicates_removed: int
    pii_redacted: dict[str, int]
    dedup_rate: float


def normalize_dataframe(
    df: pl.DataFrame,
    columns: list[str],
) -> pl.DataFrame:
    """Normalize text columns in a DataFrame.

    # TODO: Create NormalizationConfig with NFKC, strip/collapse whitespace
    # TODO: Apply normalize_text to each specified column
    # test_normalize_text checks this
    """
    # Suppress unused warnings for starter code
    _ = (df, columns, NormalizationConfig, normalize_text)
    raise NotImplementedError("TODO: Implement normalize_dataframe")


def exact_deduplicate(
    df: pl.DataFrame,
    subset: list[str],
) -> DedupResult:
    """Remove exact duplicate rows.

    # TODO: Use deduplicate_exact from aide.clean
    # test_exact_dedup checks this
    """
    _ = (df, subset, deduplicate_exact)
    raise NotImplementedError("TODO: Implement exact_deduplicate")


def key_based_deduplicate(
    df: pl.DataFrame,
    key_columns: list[str],
    sort_column: str,
) -> DedupResult:
    """Deduplicate by key, keeping most recent.

    # TODO: Use deduplicate_by_key with sort_descending=True
    # test_key_based_dedup checks this
    """
    _ = (df, key_columns, sort_column, deduplicate_by_key)
    raise NotImplementedError("TODO: Implement key_based_deduplicate")


def detect_pii_in_text(text: str) -> list[dict[str, Any]]:
    """Detect PII in text.

    # TODO: Use detect_pii with EMAIL, PHONE, SSN, CREDIT_CARD
    # TODO: Return list of match dicts
    # test_detect_pii checks this
    """
    _ = (text, detect_pii, PIIType)
    raise NotImplementedError("TODO: Implement detect_pii_in_text")


def redact_pii_in_dataframe(
    df: pl.DataFrame,
    columns: list[str],
) -> tuple[pl.DataFrame, dict[str, int]]:
    """Redact PII from specified columns.

    # TODO: Use redact_dataframe with type replacement format
    # test_redact_pii checks this
    """
    _ = (df, columns, redact_dataframe, RedactionConfig)
    raise NotImplementedError("TODO: Implement redact_pii_in_dataframe")


def clean_tickets(df: pl.DataFrame) -> tuple[pl.DataFrame, CleaningReport]:
    """Full cleaning pipeline: normalize -> deduplicate -> redact.

    # TODO: Call normalize_dataframe for subject and body
    # TODO: Call key_based_deduplicate on id, sort by updated_at
    # TODO: Call redact_pii_in_dataframe for subject and body
    # TODO: Build and return CleaningReport
    # test_full_pipeline checks this
    """
    _ = df
    raise NotImplementedError("TODO: Implement clean_tickets")


def main() -> None:
    """Main entry point."""
    from pathlib import Path

    data_dir = Path(__file__).parent.parent.parent.parent.parent / "data"
    input_path = data_dir / "tickets_dirty.jsonl"
    output_dir = data_dir / "silver" / "tickets"

    if not input_path.exists():
        print(f"Data not found at {input_path}")
        print("Run: python modules/L1/cleaning/lab/generate_data.py")
        return

    # Load data
    df = pl.read_ndjson(input_path)
    print(f"Loaded {len(df)} tickets")

    # Clean
    cleaned, report = clean_tickets(df)

    # Save
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "cleaned.parquet"
    cleaned.write_parquet(output_path)

    print("\nCleaning Report:")
    print(f"  Original rows: {report.original_rows}")
    print(f"  Final rows: {report.final_rows}")
    print(f"  Duplicates removed: {report.duplicates_removed}")
    print(f"  Dedup rate: {report.dedup_rate:.1f}%")
    print(f"  PII redacted: {report.pii_redacted}")
    print(f"\nSaved to: {output_path}")


if __name__ == "__main__":
    main()
