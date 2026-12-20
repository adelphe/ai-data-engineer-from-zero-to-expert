"""Ingestion utilities for incremental data loading.

This package provides tools for reliable, resumable data ingestion:
- IncrementalIngester: Base class for checkpoint-based ingestion
- Checkpoint: Persistent state for resumption after failures
- IngestResult: Outcome of an ingestion run

Introduced in Module 1.2 (Ingestion).
Extended in Module 2.2 (Connectors & Sync).
"""

from .base import (
    Checkpoint,
    FileIngester,
    IncrementalIngester,
    IngestResult,
)
from .retry import RetryConfig, retry_with_backoff

__all__ = [
    "Checkpoint",
    "IngestResult",
    "IncrementalIngester",
    "FileIngester",
    "retry_with_backoff",
    "RetryConfig",
]
