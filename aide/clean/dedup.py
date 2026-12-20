"""Deduplication utilities.

This module provides functions for removing duplicate records:
- Exact deduplication based on column values
- Key-based deduplication with conflict resolution
- Duplicate detection and reporting
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Literal

import polars as pl


@dataclass
class DedupResult:
    """Result of a deduplication operation.

    Attributes:
        deduplicated: DataFrame with duplicates removed.
        original_count: Number of rows before deduplication.
        final_count: Number of rows after deduplication.
        duplicates_removed: Number of duplicate rows removed.
        duplicate_groups: Number of duplicate groups found.
        duplicate_keys: Keys that had duplicates (optional).
    """

    deduplicated: pl.DataFrame
    original_count: int
    final_count: int
    duplicates_removed: int
    duplicate_groups: int
    duplicate_keys: list[Any] = field(default_factory=list)

    @property
    def dedup_rate(self) -> float:
        """Percentage of rows that were duplicates."""
        if self.original_count == 0:
            return 0.0
        return self.duplicates_removed / self.original_count * 100


def compute_row_hash(
    df: pl.DataFrame,
    columns: list[str] | None = None,
) -> pl.Series:
    """Compute hash for each row based on specified columns.

    Args:
        df: DataFrame to hash.
        columns: Columns to include in hash. All columns if None.

    Returns:
        Series of hash strings.
    """
    cols = columns or df.columns

    # Concatenate columns as strings and hash
    concat_expr = pl.concat_str(
        [pl.col(c).cast(pl.Utf8).fill_null("__NULL__") for c in cols],
        separator="|",
    )

    return df.select(concat_expr.alias("_concat")).to_series().map_elements(
        lambda x: hashlib.md5(x.encode()).hexdigest(),
        return_dtype=pl.Utf8,
    )


def find_duplicates(
    df: pl.DataFrame,
    subset: list[str] | None = None,
) -> pl.DataFrame:
    """Find duplicate rows in a DataFrame.

    Returns all rows that have duplicates (including originals),
    sorted by the duplicate key.

    Args:
        df: DataFrame to check.
        subset: Columns to check for duplicates. All columns if None.

    Returns:
        DataFrame containing only duplicate rows.

    Example:
        >>> df = pl.DataFrame({"id": [1, 2, 1, 3], "name": ["a", "b", "a", "c"]})
        >>> duplicates = find_duplicates(df, subset=["id"])
        >>> len(duplicates)
        2  # Both rows with id=1
    """
    cols = subset or df.columns

    # Find duplicate rows
    duplicates = df.filter(pl.struct(cols).is_duplicated())

    # Sort by duplicate key for readability
    return duplicates.sort(cols)


def deduplicate_exact(
    df: pl.DataFrame,
    subset: list[str] | None = None,
    keep: Literal["first", "last", "none"] = "first",
) -> DedupResult:
    """Remove exact duplicate rows.

    Args:
        df: DataFrame to deduplicate.
        subset: Columns to check for duplicates. All columns if None.
        keep: Which duplicate to keep:
            - "first": Keep first occurrence
            - "last": Keep last occurrence
            - "none": Remove all duplicates

    Returns:
        DedupResult with deduplicated data and statistics.

    Example:
        >>> df = pl.DataFrame({"id": [1, 2, 1], "value": [10, 20, 10]})
        >>> result = deduplicate_exact(df, subset=["id", "value"])
        >>> result.final_count
        2
    """
    original_count = len(df)
    cols = subset or df.columns

    # Count duplicate groups
    duplicate_mask = pl.struct(cols).is_duplicated()
    duplicated_rows = df.filter(duplicate_mask)
    duplicate_groups = duplicated_rows.select(cols).unique().height

    if keep == "none":
        # Remove all duplicates
        deduplicated = df.filter(~duplicate_mask)
    else:
        # Keep first or last
        deduplicated = df.unique(subset=cols, keep=keep)

    final_count = len(deduplicated)

    return DedupResult(
        deduplicated=deduplicated,
        original_count=original_count,
        final_count=final_count,
        duplicates_removed=original_count - final_count,
        duplicate_groups=duplicate_groups,
    )


def deduplicate_by_key(
    df: pl.DataFrame,
    key_columns: list[str],
    sort_columns: list[str] | None = None,
    sort_descending: bool = False,
    conflict_resolver: Callable[[pl.DataFrame], pl.DataFrame] | None = None,
) -> DedupResult:
    """Deduplicate by key with configurable conflict resolution.

    When multiple rows share the same key, this function determines
    which row to keep. Options include:

    1. Sort by column(s) and keep first/last
    2. Custom resolver function

    Args:
        df: DataFrame to deduplicate.
        key_columns: Columns that define uniqueness.
        sort_columns: Columns to sort by before keeping first.
        sort_descending: Sort in descending order (keep most recent, highest, etc.).
        conflict_resolver: Custom function to resolve duplicates.
            Takes a DataFrame of duplicates for one key and returns
            a single-row DataFrame.

    Returns:
        DedupResult with deduplicated data and statistics.

    Example:
        >>> df = pl.DataFrame({
        ...     "customer_id": [1, 1, 2],
        ...     "order_date": ["2024-01-01", "2024-01-15", "2024-01-10"],
        ...     "amount": [100, 200, 150],
        ... })
        >>> # Keep most recent order per customer
        >>> result = deduplicate_by_key(
        ...     df,
        ...     key_columns=["customer_id"],
        ...     sort_columns=["order_date"],
        ...     sort_descending=True,
        ... )
        >>> result.final_count
        2
    """
    original_count = len(df)

    # Find duplicate keys
    duplicate_mask = pl.struct(key_columns).is_duplicated()
    duplicate_groups = df.filter(duplicate_mask).select(key_columns).unique().height

    # Track duplicate keys
    duplicate_keys = (
        df.filter(duplicate_mask)
        .select(key_columns)
        .unique()
        .to_dicts()
    )

    if conflict_resolver is not None:
        # Group by key and apply resolver
        groups = df.group_by(key_columns, maintain_order=True)
        resolved_groups = []

        for _key, group in groups:
            if len(group) == 1:
                resolved_groups.append(group)
            else:
                resolved = conflict_resolver(group)
                resolved_groups.append(resolved)

        deduplicated = pl.concat(resolved_groups)
    else:
        # Sort and keep first
        df_sorted = (
            df.sort(sort_columns, descending=sort_descending) if sort_columns else df
        )
        deduplicated = df_sorted.unique(subset=key_columns, keep="first")

    final_count = len(deduplicated)

    return DedupResult(
        deduplicated=deduplicated,
        original_count=original_count,
        final_count=final_count,
        duplicates_removed=original_count - final_count,
        duplicate_groups=duplicate_groups,
        duplicate_keys=duplicate_keys,
    )
