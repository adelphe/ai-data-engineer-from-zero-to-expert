"""Brute-force vector index for exact nearest neighbor search.

This is a reference implementation that searches all vectors exhaustively.
Use this for small datasets (< 10,000 vectors) or as a baseline for testing
approximate indexes.

Time complexity: O(n * d) per query
Space complexity: O(n * d)

Where n = number of vectors, d = dimension
"""

from typing import Any

import numpy as np


class BruteForceIndex:
    """Exact nearest neighbor search using brute-force comparison.

    Useful for:
    - Small datasets where speed doesn't matter
    - Testing/validating approximate indexes
    - Understanding the fundamentals of vector search

    Example:
        >>> index = BruteForceIndex(dimension=384)
        >>> index.add(embeddings, ids)
        >>> results = index.search(query, k=10)
    """

    def __init__(self, dimension: int, metric: str = "cosine") -> None:
        """Initialize the brute-force index.

        Args:
            dimension: Vector dimension
            metric: Distance metric ("cosine" or "l2")
        """
        self._dimension = dimension
        self._metric = metric

        # Storage
        self._embeddings: np.ndarray | None = None
        self._ids: list[str] = []
        self._metadata: list[dict[str, Any]] = []

    @property
    def dimension(self) -> int:
        return self._dimension

    @property
    def count(self) -> int:
        return len(self._ids)

    def add(
        self,
        embeddings: np.ndarray,
        ids: list[str],
        metadata: list[dict[str, Any]] | None = None,
    ) -> None:
        """Add vectors to the index."""
        if len(embeddings) == 0:
            return

        embeddings = np.array(embeddings, dtype=np.float32)
        if embeddings.ndim == 1:
            embeddings = embeddings.reshape(1, -1)

        if embeddings.shape[1] != self._dimension:
            raise ValueError(f"Expected dimension {self._dimension}, got {embeddings.shape[1]}")

        # Normalize for cosine similarity
        if self._metric == "cosine":
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            norms = np.maximum(norms, 1e-10)
            embeddings = embeddings / norms

        # Append to storage
        if self._embeddings is None:
            self._embeddings = embeddings
        else:
            self._embeddings = np.vstack([self._embeddings, embeddings])

        self._ids.extend(ids)

        if metadata:
            self._metadata.extend(metadata)
        else:
            self._metadata.extend([{} for _ in ids])

    def search(
        self,
        query_embedding: np.ndarray,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[tuple[str, float]]:
        """Search for similar vectors."""
        if self._embeddings is None or len(self._ids) == 0:
            return []

        query = np.array(query_embedding, dtype=np.float32)
        if query.ndim == 1:
            query = query.reshape(1, -1)

        # Normalize query for cosine similarity
        if self._metric == "cosine":
            norm = np.linalg.norm(query)
            if norm > 1e-10:
                query = query / norm

        # Compute similarities
        if self._metric == "cosine":
            # Dot product of normalized vectors = cosine similarity
            scores = (self._embeddings @ query.T).flatten()
        else:
            # L2 distance (convert to similarity)
            distances = np.linalg.norm(self._embeddings - query, axis=1)
            scores = -distances  # Higher is better

        # Apply filters
        if filters:
            mask = np.ones(len(self._ids), dtype=bool)
            for key, value in filters.items():
                for i, meta in enumerate(self._metadata):
                    if meta.get(key) != value:
                        mask[i] = False
            scores = np.where(mask, scores, -np.inf)

        # Get top-k
        k = min(k, len(self._ids))
        top_indices = np.argsort(scores)[::-1][:k]

        results = []
        for idx in top_indices:
            if scores[idx] > -np.inf:
                results.append((self._ids[idx], float(scores[idx])))

        return results

    def delete(self, ids: list[str]) -> int:
        """Delete vectors by ID."""
        if not ids or self._embeddings is None:
            return 0

        ids_to_delete = set(ids)
        keep_mask = [id_ not in ids_to_delete for id_ in self._ids]

        if not any(keep_mask):
            # Delete everything
            deleted = len(self._ids)
            self._embeddings = None
            self._ids = []
            self._metadata = []
            return deleted

        deleted = sum(1 for keep in keep_mask if not keep)

        self._embeddings = self._embeddings[keep_mask]
        self._ids = [id_ for id_, keep in zip(self._ids, keep_mask) if keep]
        self._metadata = [m for m, keep in zip(self._metadata, keep_mask) if keep]

        return deleted

    def get_by_id(self, id_: str) -> tuple[np.ndarray, dict[str, Any]] | None:
        """Get a vector and its metadata by ID."""
        if self._embeddings is None:
            return None
        try:
            idx = self._ids.index(id_)
            return self._embeddings[idx], self._metadata[idx]
        except ValueError:
            return None
