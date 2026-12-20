"""Data cleaning pipeline for Northpeak tickets - Solution.

This module demonstrates:
- Text normalization (Unicode, whitespace)
- Exact and key-based deduplication
- PII detection and redaction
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

    Applies NFKC Unicode normalization and whitespace stripping/collapsing.
    """
    config = NormalizationConfig(
        unicode_form="NFKC",
        strip_whitespace=True,
        collapse_whitespace=True,
    )

    result = df.clone()
    for col in columns:
        if col not in result.columns:
            continue

        # Apply normalize_text to each value
        col_data = result[col].to_list()
        normalized_data = [
            normalize_text(value, config) if value is not None else None
            for value in col_data
        ]
        result = result.with_columns(pl.Series(col, normalized_data))

    return result


def exact_deduplicate(
    df: pl.DataFrame,
    subset: list[str],
) -> DedupResult:
    """Remove exact duplicate rows."""
    return deduplicate_exact(df, subset=subset, keep="first")


def key_based_deduplicate(
    df: pl.DataFrame,
    key_columns: list[str],
    sort_column: str,
) -> DedupResult:
    """Deduplicate by key, keeping most recent."""
    return deduplicate_by_key(
        df,
        key_columns=key_columns,
        sort_columns=[sort_column],
        sort_descending=True,
    )


def detect_pii_in_text(text: str) -> list[dict[str, Any]]:
    """Detect PII in text.

    Looks for email, phone, SSN, and credit card patterns.
    """
    types_to_detect = {
        PIIType.EMAIL,
        PIIType.PHONE,
        PIIType.SSN,
        PIIType.CREDIT_CARD,
    }

    matches = detect_pii(text, types=types_to_detect)
    return [match.to_dict() for match in matches]


def redact_pii_in_dataframe(
    df: pl.DataFrame,
    columns: list[str],
) -> tuple[pl.DataFrame, dict[str, int]]:
    """Redact PII from specified columns.

    Uses type replacement format (e.g., [EMAIL], [PHONE]).
    """
    config = RedactionConfig(
        types_to_redact={
            PIIType.EMAIL,
            PIIType.PHONE,
            PIIType.SSN,
            PIIType.CREDIT_CARD,
        },
        replacement_format="type",
    )

    return redact_dataframe(df, columns, config)


def clean_tickets(df: pl.DataFrame) -> tuple[pl.DataFrame, CleaningReport]:
    """Full cleaning pipeline: normalize -> deduplicate -> redact.

    Steps:
    1. Normalize text in subject and body columns
    2. Deduplicate by ticket id, keeping most recent (by updated_at)
    3. Redact PII from subject and body columns

    Returns cleaned DataFrame and a CleaningReport with statistics.
    """
    original_rows = len(df)

    # Step 1: Normalize text columns
    normalized = normalize_dataframe(df, ["subject", "body"])

    # Step 2: Key-based deduplication (keep most recent version of each ticket)
    dedup_result = key_based_deduplicate(
        normalized,
        key_columns=["id"],
        sort_column="updated_at",
    )
    deduped = dedup_result.deduplicated

    # Step 3: Redact PII
    cleaned, pii_counts = redact_pii_in_dataframe(deduped, ["subject", "body"])

    # Build report
    report = CleaningReport(
        original_rows=original_rows,
        final_rows=len(cleaned),
        duplicates_removed=dedup_result.duplicates_removed,
        pii_redacted=pii_counts,
        dedup_rate=dedup_result.dedup_rate,
    )

    return cleaned, report


def main() -> None:
    """Main entry point."""
    from pathlib import Path

    data_dir = Path(__file__).parent.parent.parent / "data"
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
