"""Cleaning and transformation utilities.

This package provides tools for data cleaning:
- Text normalization (Unicode, whitespace, case)
- Deduplication (exact and near-duplicate)
- PII detection and redaction
- Type coercion and validation

Introduced in Module 1.3 (Cleaning & Transformation).
Extended in Module 2.3 (Document Processing).
"""

from .dedup import (
    DedupResult,
    deduplicate_by_key,
    deduplicate_exact,
    find_duplicates,
)
from .normalize import (
    NormalizationConfig,
    normalize_text,
    normalize_unicode,
    normalize_whitespace,
)
from .pii import (
    PIIMatch,
    PIIType,
    RedactionConfig,
    detect_pii,
    redact_dataframe,
    redact_pii,
)

__all__ = [
    # normalize.py
    "normalize_text",
    "normalize_unicode",
    "normalize_whitespace",
    "NormalizationConfig",
    # dedup.py
    "deduplicate_exact",
    "deduplicate_by_key",
    "find_duplicates",
    "DedupResult",
    # pii.py
    "detect_pii",
    "redact_pii",
    "redact_dataframe",
    "PIIType",
    "PIIMatch",
    "RedactionConfig",
]
