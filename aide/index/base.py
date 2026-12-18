"""Base classes and protocols for indexing.

This module defines the core abstractions:
- Chunk: A piece of text with metadata and embedding
- SearchResult: A search hit with score
- VectorIndex: Protocol for vector search implementations
"""

from dataclasses import dataclass, field
from typing import Any, Protocol

import numpy as np


@dataclass
class Chunk:
    """A chunk of text with its embedding and metadata.

    Attributes:
        id: Unique identifier for this chunk
        text: The text content
        embedding: Vector representation (may be None before indexing)
        metadata: Arbitrary metadata (source, page, permissions, etc.)
        source_doc: ID of the source document
    """

    id: str
    text: str
    embedding: np.ndarray | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    source_doc: str = ""

    def __post_init__(self) -> None:
        if self.embedding is not None and not isinstance(self.embedding, np.ndarray):
            self.embedding = np.array(self.embedding, dtype=np.float32)


@dataclass
class SearchResult:
    """A search result with score.

    Attributes:
        chunk_id: ID of the matching chunk
        score: Relevance score (higher is better)
        text: The chunk text (optional, for convenience)
        metadata: The chunk metadata (optional)
    """

    chunk_id: str
    score: float
    text: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


class VectorIndex(Protocol):
    """Protocol for vector similarity search.

    Implementations must support:
    - Adding vectors with IDs and metadata
    - Searching for similar vectors
    - Deleting vectors by ID
    - Optional metadata filtering
    """

    @property
    def dimension(self) -> int:
        """Return the vector dimension."""
        ...

    @property
    def count(self) -> int:
        """Return the number of indexed vectors."""
        ...

    def add(
        self,
        embeddings: np.ndarray,
        ids: list[str],
        metadata: list[dict[str, Any]] | None = None,
    ) -> None:
        """Add vectors to the index.

        Args:
            embeddings: Array of shape (n, dimension)
            ids: List of unique IDs
            metadata: Optional list of metadata dicts
        """
        ...

    def search(
        self,
        query_embedding: np.ndarray,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[tuple[str, float]]:
        """Search for similar vectors.

        Args:
            query_embedding: Query vector of shape (dimension,)
            k: Number of results to return
            filters: Optional metadata filters

        Returns:
            List of (id, score) tuples, sorted by score descending
        """
        ...

    def delete(self, ids: list[str]) -> int:
        """Delete vectors by ID.

        Args:
            ids: List of IDs to delete

        Returns:
            Number of vectors actually deleted
        """
        ...
