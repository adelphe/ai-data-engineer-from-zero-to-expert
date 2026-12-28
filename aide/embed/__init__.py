"""Embedding utilities for the AI Data Engineer course.

This module provides embedders for converting text to vectors.
The HashingEmbedder is deterministic and requires no model downloads.

Caching and batching utilities help with efficient embedding jobs:
- CachingEmbedder: Caches embeddings by content hash and model version
- BatchingEmbedder: Splits large jobs into manageable batches

Example:
    >>> from aide.embed import HashingEmbedder, CachingEmbedder
    >>> base = HashingEmbedder(dimension=384)
    >>> embedder = CachingEmbedder(base, model_version="1.0")
    >>> embeddings = embedder.embed_with_ids(["Hello"], ["doc1"])
"""

from .base import BaseEmbedder, Embedder, EmbedderConfig
from .batch import BatchingEmbedder, EmbeddingResult, batch_texts, estimate_batches
from .cache import (
    CacheEntry,
    CachingEmbedder,
    DiskCache,
    EmbeddingCache,
    InMemoryCache,
    compute_content_hash,
)
from .hashing import HashingEmbedder

__all__ = [
    # Base
    "Embedder",
    "BaseEmbedder",
    "EmbedderConfig",
    # Implementations
    "HashingEmbedder",
    # Caching
    "CachingEmbedder",
    "CacheEntry",
    "EmbeddingCache",
    "InMemoryCache",
    "DiskCache",
    "compute_content_hash",
    # Batching
    "BatchingEmbedder",
    "EmbeddingResult",
    "batch_texts",
    "estimate_batches",
]
