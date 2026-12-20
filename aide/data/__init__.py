"""Data utilities for tabular data processing.

This package provides utilities for working with Polars and DuckDB,
including schema helpers, format converters, and consistency checks.

Introduced in Module 0.3 (Tabular Data).
Extended in Module 1.1 (Data Management), 2.1 (Features).
"""

from .frames import (
    polars_to_duckdb,
    duckdb_to_polars,
    compare_results,
    schema_to_dict,
)
from .manifest import (
    SplitInfo,
    DatasetCard,
    DatasetManifest,
    LeakageFreeSplitter,
    compute_content_hash,
    create_manifest,
)

__all__ = [
    # frames.py
    "polars_to_duckdb",
    "duckdb_to_polars",
    "compare_results",
    "schema_to_dict",
    # manifest.py
    "SplitInfo",
    "DatasetCard",
    "DatasetManifest",
    "LeakageFreeSplitter",
    "compute_content_hash",
    "create_manifest",
]
