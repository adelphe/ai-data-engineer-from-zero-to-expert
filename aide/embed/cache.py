"""Caching embedder for efficient re-embedding.

The CachingEmbedder wraps any embedder and caches results to avoid
recomputing embeddings for unchanged content. It uses content hashes
and model version tags to ensure cache validity.
"""

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol, cast

import numpy as np

from .base import Embedder


@dataclass
class CacheEntry:
    """A cached embedding entry."""

    content_hash: str
    model_id: str
    model_version: str
    embedding: np.ndarray

    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization."""
        return {
            "content_hash": self.content_hash,
            "model_id": self.model_id,
            "model_version": self.model_version,
            "embedding": self.embedding.tolist(),
        }

    @classmethod
    def from_dict(cls, data: dict) -> "CacheEntry":
        """Create from dictionary."""
        return cls(
            content_hash=data["content_hash"],
            model_id=data["model_id"],
            model_version=data["model_version"],
            embedding=np.array(data["embedding"], dtype=np.float32),
        )


class EmbeddingCache(Protocol):
    """Protocol for embedding caches."""

    def get(self, key: str) -> CacheEntry | None:
        """Get a cached entry by key."""
        ...

    def put(self, key: str, entry: CacheEntry) -> None:
        """Store an entry in the cache."""
        ...

    def has(self, key: str) -> bool:
        """Check if key exists in cache."""
        ...

    def invalidate(self, key: str) -> None:
        """Remove an entry from the cache."""
        ...

    def clear(self) -> None:
        """Clear all cached entries."""
        ...


class InMemoryCache:
    """Simple in-memory embedding cache.

    Fast but non-persistent. Use for testing or short-lived processes.

    Example:
        >>> cache = InMemoryCache()
        >>> entry = CacheEntry("hash123", "model-v1", "1.0", np.zeros(384))
        >>> cache.put("doc1", entry)
        >>> cache.has("doc1")
        True
    """

    def __init__(self, max_size: int = 10000) -> None:
        """Initialize the cache.

        Args:
            max_size: Maximum number of entries to store.
        """
        self._cache: dict[str, CacheEntry] = {}
        self._max_size = max_size
        self._access_order: list[str] = []

    def get(self, key: str) -> CacheEntry | None:
        """Get a cached entry by key."""
        entry = self._cache.get(key)
        if entry is not None:
            # Move to end for LRU
            if key in self._access_order:
                self._access_order.remove(key)
            self._access_order.append(key)
        return entry

    def put(self, key: str, entry: CacheEntry) -> None:
        """Store an entry in the cache."""
        if key not in self._cache and len(self._cache) >= self._max_size:
            # Evict oldest entry
            oldest = self._access_order.pop(0)
            del self._cache[oldest]

        self._cache[key] = entry
        if key in self._access_order:
            self._access_order.remove(key)
        self._access_order.append(key)

    def has(self, key: str) -> bool:
        """Check if key exists in cache."""
        return key in self._cache

    def invalidate(self, key: str) -> None:
        """Remove an entry from the cache."""
        if key in self._cache:
            del self._cache[key]
        if key in self._access_order:
            self._access_order.remove(key)

    def clear(self) -> None:
        """Clear all cached entries."""
        self._cache.clear()
        self._access_order.clear()

    def size(self) -> int:
        """Return the number of cached entries."""
        return len(self._cache)


class DiskCache:
    """Persistent disk-based embedding cache.

    Stores embeddings as JSON files for persistence across sessions.
    Use for production or long-running processes.

    Example:
        >>> cache = DiskCache("/tmp/embed_cache")
        >>> entry = CacheEntry("hash123", "model-v1", "1.0", np.zeros(384))
        >>> cache.put("doc1", entry)
        >>> cache.has("doc1")
        True
    """

    def __init__(self, cache_dir: str | Path) -> None:
        """Initialize the disk cache.

        Args:
            cache_dir: Directory to store cache files.
        """
        self._cache_dir = Path(cache_dir)
        self._cache_dir.mkdir(parents=True, exist_ok=True)

    def _key_to_path(self, key: str) -> Path:
        """Convert a cache key to a file path."""
        # Hash the key to avoid filesystem issues
        key_hash = hashlib.sha256(key.encode()).hexdigest()[:32]
        return self._cache_dir / f"{key_hash}.json"

    def get(self, key: str) -> CacheEntry | None:
        """Get a cached entry by key."""
        path = self._key_to_path(key)
        if not path.exists():
            return None
        try:
            with open(path) as f:
                data = json.load(f)
            return CacheEntry.from_dict(data)
        except (json.JSONDecodeError, KeyError):
            return None

    def put(self, key: str, entry: CacheEntry) -> None:
        """Store an entry in the cache."""
        path = self._key_to_path(key)
        with open(path, "w") as f:
            json.dump(entry.to_dict(), f)

    def has(self, key: str) -> bool:
        """Check if key exists in cache."""
        return self._key_to_path(key).exists()

    def invalidate(self, key: str) -> None:
        """Remove an entry from the cache."""
        path = self._key_to_path(key)
        if path.exists():
            path.unlink()

    def clear(self) -> None:
        """Clear all cached entries."""
        for path in self._cache_dir.glob("*.json"):
            path.unlink()


def compute_content_hash(text: str) -> str:
    """Compute a stable hash of text content.

    Used to detect when content has changed and needs re-embedding.

    Args:
        text: Text to hash.

    Returns:
        Hex digest of SHA-256 hash.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class CachingEmbedder:
    """Embedder wrapper that caches results.

    Wraps any embedder and caches embeddings by content hash and model version.
    When content changes, the cache is automatically invalidated for that item.

    Example:
        >>> from aide.embed import HashingEmbedder
        >>> base = HashingEmbedder(dimension=384)
        >>> embedder = CachingEmbedder(base, model_version="1.0")
        >>> embedder.embed_with_ids(["Hello"], ["doc1"])  # Computes
        >>> embedder.embed_with_ids(["Hello"], ["doc1"])  # Uses cache
        >>> embedder.cache_stats()
        {'hits': 1, 'misses': 1, 'hit_rate': 0.5}
    """

    base_embedder: Embedder
    model_version: str = "1.0"
    cache: InMemoryCache | DiskCache = field(default_factory=InMemoryCache)
    _hits: int = field(default=0, init=False)
    _misses: int = field(default=0, init=False)

    @property
    def dimension(self) -> int:
        """Return the embedding dimension."""
        return self.base_embedder.dimension

    @property
    def model_id(self) -> str:
        """Return the base model ID."""
        return self.base_embedder.model_id

    def _cache_key(self, doc_id: str) -> str:
        """Generate a cache key for a document."""
        return f"{self.model_id}:{self.model_version}:{doc_id}"

    def _is_cache_valid(self, entry: CacheEntry, content_hash: str) -> bool:
        """Check if a cached entry is still valid."""
        return (
            entry.content_hash == content_hash
            and entry.model_id == self.model_id
            and entry.model_version == self.model_version
        )

    def embed_with_ids(
        self,
        texts: list[str],
        doc_ids: list[str],
    ) -> np.ndarray:
        """Embed texts with caching by document ID.

        Args:
            texts: List of texts to embed.
            doc_ids: List of document IDs corresponding to texts.

        Returns:
            numpy array of shape (len(texts), dimension).
        """
        if len(texts) != len(doc_ids):
            raise ValueError("texts and doc_ids must have same length")

        embeddings = np.zeros((len(texts), self.dimension), dtype=np.float32)
        to_embed_indices: list[int] = []
        to_embed_texts: list[str] = []

        # Check cache for each text
        for i, (text, doc_id) in enumerate(zip(texts, doc_ids)):
            content_hash = compute_content_hash(text)
            cache_key = self._cache_key(doc_id)
            entry = self.cache.get(cache_key)

            if entry is not None and self._is_cache_valid(entry, content_hash):
                # Cache hit
                embeddings[i] = entry.embedding
                self._hits += 1
            else:
                # Cache miss - need to compute
                to_embed_indices.append(i)
                to_embed_texts.append(text)
                self._misses += 1

        # Compute embeddings for cache misses
        if to_embed_texts:
            new_embeddings = self.base_embedder.embed(to_embed_texts)

            for j, idx in enumerate(to_embed_indices):
                text = texts[idx]
                doc_id = doc_ids[idx]
                embedding = new_embeddings[j]

                embeddings[idx] = embedding

                # Store in cache
                entry = CacheEntry(
                    content_hash=compute_content_hash(text),
                    model_id=self.model_id,
                    model_version=self.model_version,
                    embedding=embedding,
                )
                self.cache.put(self._cache_key(doc_id), entry)

        return embeddings

    def invalidate(self, doc_id: str) -> None:
        """Invalidate the cache for a document.

        Args:
            doc_id: Document ID to invalidate.
        """
        self.cache.invalidate(self._cache_key(doc_id))

    def cache_stats(self) -> dict:
        """Return cache statistics.

        Returns:
            Dictionary with hits, misses, and hit_rate.
        """
        total = self._hits + self._misses
        return {
            "hits": self._hits,
            "misses": self._misses,
            "hit_rate": self._hits / total if total > 0 else 0.0,
        }

    def reset_stats(self) -> None:
        """Reset cache statistics."""
        self._hits = 0
        self._misses = 0
