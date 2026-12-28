"""Embedding job with cache and model versioning - Solution.

This module provides functions for efficient embedding with batching,
caching, and model version management.
"""

import numpy as np

from aide.embed import (
    BatchingEmbedder,
    CachingEmbedder,
    DiskCache,
    HashingEmbedder,
    InMemoryCache,
)
from aide.embed.cache import compute_content_hash as _compute_content_hash


# -----------------------------------------------------------------------------
# Part 1: Basic Embedding (20 points)
# -----------------------------------------------------------------------------


def create_embedder(dimension: int = 384) -> HashingEmbedder:
    """Create a HashingEmbedder with the specified dimension."""
    return HashingEmbedder(dimension=dimension, normalize=True)


def embed_texts(embedder, texts: list[str]) -> np.ndarray:
    """Embed a list of texts."""
    return embedder.embed(texts)


# -----------------------------------------------------------------------------
# Part 2: Batching (20 points)
# -----------------------------------------------------------------------------


def create_batching_embedder(
    base_embedder,
    batch_size: int = 32,
) -> BatchingEmbedder:
    """Create a batching embedder wrapper."""
    return BatchingEmbedder(base_embedder, batch_size=batch_size)


def count_batches(num_texts: int, batch_size: int) -> int:
    """Calculate the number of batches needed."""
    if num_texts == 0:
        return 0
    return (num_texts + batch_size - 1) // batch_size


# -----------------------------------------------------------------------------
# Part 3: Caching (30 points)
# -----------------------------------------------------------------------------


def create_caching_embedder(
    base_embedder,
    model_version: str,
    cache=None,
) -> CachingEmbedder:
    """Create a caching embedder wrapper."""
    if cache is None:
        cache = InMemoryCache()
    return CachingEmbedder(
        base_embedder=base_embedder,
        model_version=model_version,
        cache=cache,
    )


def embed_with_cache(
    embedder: CachingEmbedder,
    texts: list[str],
    doc_ids: list[str],
) -> np.ndarray:
    """Embed texts using the caching embedder."""
    return embedder.embed_with_ids(texts, doc_ids)


def get_cache_stats(embedder: CachingEmbedder) -> dict:
    """Get cache statistics from a caching embedder."""
    return embedder.cache_stats()


# -----------------------------------------------------------------------------
# Part 4: Model Versioning (30 points)
# -----------------------------------------------------------------------------


def compute_content_hash(text: str) -> str:
    """Compute a SHA-256 hash of the text content."""
    return _compute_content_hash(text)


def needs_reembedding(
    embedder: CachingEmbedder,
    doc_id: str,
    new_content: str,
) -> bool:
    """Check if a document needs re-embedding."""
    cache_key = embedder._cache_key(doc_id)
    entry = embedder.cache.get(cache_key)

    if entry is None:
        return True

    new_hash = compute_content_hash(new_content)
    return entry.content_hash != new_hash


def create_versioned_pipeline(
    cache_dir: str,
    model_version: str,
    batch_size: int = 32,
):
    """Create a complete embedding pipeline with batching, caching, and versioning."""
    base = HashingEmbedder(dimension=384, normalize=True)
    batching = BatchingEmbedder(base, batch_size=batch_size)
    cache = DiskCache(cache_dir)
    return CachingEmbedder(
        base_embedder=batching,
        model_version=model_version,
        cache=cache,
    )
