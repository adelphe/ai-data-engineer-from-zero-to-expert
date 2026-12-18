"""Hybrid retrieval implementation for Lab 2.6.

This module contains the classes you need to implement:
- BruteForceIndex: Exact vector search
- BM25Index: Lexical search
- HybridRetriever: Combines both with RRF

Each class has TODO comments indicating which test verifies it.
"""

from dataclasses import dataclass, field
from typing import Any

import numpy as np
from rank_bm25 import BM25Okapi


# ============================================================================
# Data Classes (provided - no changes needed)
# ============================================================================


@dataclass
class Chunk:
    """A chunk of text with embedding and metadata."""

    id: str
    text: str
    embedding: np.ndarray | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    source_doc: str = ""


@dataclass
class SearchResult:
    """A search result with score."""

    chunk_id: str
    score: float
    text: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)


# ============================================================================
# Brute Force Index (implement this)
# ============================================================================


class BruteForceIndex:
    """Exact nearest neighbor search using brute-force comparison.

    TODO: Implement this class (test_brute_force_search, test_brute_force_filters)

    The index should:
    1. Store embeddings as a numpy array
    2. Normalize vectors for cosine similarity
    3. Support search with optional metadata filters
    4. Support delete by ID
    """

    def __init__(self, dimension: int, metric: str = "cosine") -> None:
        """Initialize the brute-force index.

        Args:
            dimension: Vector dimension
            metric: Distance metric ("cosine" or "l2")
        """
        self._dimension = dimension
        self._metric = metric

        # Storage - you may add more attributes as needed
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
        """Add vectors to the index.

        TODO: Implement this method

        Steps:
        1. Convert embeddings to float32 numpy array
        2. Normalize vectors if using cosine similarity
        3. Append to existing storage (or initialize if empty)
        4. Store IDs and metadata
        """
        # Your code here
        pass

    def search(
        self,
        query_embedding: np.ndarray,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[tuple[str, float]]:
        """Search for similar vectors.

        TODO: Implement this method

        Steps:
        1. Return empty list if no embeddings stored
        2. Normalize query if using cosine similarity
        3. Compute similarity scores (dot product for cosine)
        4. Apply filters: set score to -inf for non-matching metadata
        5. Return top-k (id, score) tuples sorted by score descending
        """
        # Your code here
        pass

    def delete(self, ids: list[str]) -> int:
        """Delete vectors by ID.

        TODO: Implement this method

        Steps:
        1. Find indices of IDs to delete
        2. Keep only non-deleted rows in embeddings, ids, metadata
        3. Return count of deleted items
        """
        # Your code here
        pass


# ============================================================================
# BM25 Index (implement this)
# ============================================================================


class BM25Index:
    """BM25 lexical search index.

    TODO: Implement this class (test_bm25_search)

    Uses the rank_bm25 library for scoring.
    """

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        """Initialize the BM25 index."""
        self.k1 = k1
        self.b = b

        self._texts: list[str] = []
        self._ids: list[str] = []
        self._metadata: list[dict[str, Any]] = []
        self._tokenized: list[list[str]] = []
        self._bm25: BM25Okapi | None = None

    @property
    def count(self) -> int:
        return len(self._ids)

    def _tokenize(self, text: str) -> list[str]:
        """Simple whitespace tokenizer."""
        return text.lower().split()

    def _rebuild_index(self) -> None:
        """Rebuild BM25 index from stored documents."""
        if not self._tokenized:
            self._bm25 = None
            return
        self._bm25 = BM25Okapi(self._tokenized, k1=self.k1, b=self.b)

    def add(
        self,
        texts: list[str],
        ids: list[str],
        metadata: list[dict[str, Any]] | None = None,
    ) -> None:
        """Add documents to the index.

        TODO: Implement this method

        Steps:
        1. For each text: store text, id, metadata, tokenized version
        2. Rebuild the BM25 index
        """
        # Your code here
        pass

    def search(
        self,
        query: str,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[tuple[str, float]]:
        """Search for documents matching the query.

        TODO: Implement this method

        Steps:
        1. Return empty list if no documents or no BM25 index
        2. Tokenize query
        3. Get BM25 scores for all documents
        4. Apply filters (set score to -1 for non-matching)
        5. Return top-k (id, score) tuples with positive scores
        """
        # Your code here
        pass

    def delete(self, ids: list[str]) -> int:
        """Delete documents by ID.

        TODO: Implement this method

        Steps:
        1. Create mask of IDs to keep
        2. Filter all storage lists
        3. Rebuild BM25 index
        4. Return count of deleted items
        """
        # Your code here
        pass


# ============================================================================
# Hybrid Retriever (implement this)
# ============================================================================


class HybridRetriever:
    """Hybrid retriever combining vector and BM25 search.

    TODO: Implement this class (test_hybrid_search, test_rrf_fusion,
          test_delete_consistency, test_upsert, test_hybrid_filters)

    Uses Reciprocal Rank Fusion (RRF) to combine rankings.
    """

    def __init__(
        self,
        vector_index: BruteForceIndex,
        bm25_index: BM25Index,
        alpha: float = 0.5,
        rrf_k: int = 60,
    ) -> None:
        """Initialize the hybrid retriever.

        Args:
            vector_index: Index for vector similarity search
            bm25_index: Index for BM25 lexical search
            alpha: Weight for vector results (1-alpha for BM25)
            rrf_k: RRF ranking constant
        """
        self.vector_index = vector_index
        self.bm25_index = bm25_index
        self.alpha = alpha
        self.rrf_k = rrf_k

        # Store chunk data for retrieval
        self._chunks: dict[str, Chunk] = {}

    @property
    def count(self) -> int:
        return len(self._chunks)

    def add(self, chunks: list[Chunk]) -> None:
        """Add chunks to both indexes.

        TODO: Implement this method

        Steps:
        1. Store chunks in self._chunks dict
        2. Extract embeddings, ids, metadata for vector index
        3. Add to vector index
        4. Extract texts, ids, metadata for BM25 index
        5. Add to BM25 index
        """
        # Your code here
        pass

    def _rrf_combine(
        self,
        vector_results: list[tuple[str, float]],
        bm25_results: list[tuple[str, float]],
    ) -> dict[str, float]:
        """Combine results using Reciprocal Rank Fusion.

        RRF score = alpha * 1/(k + rank_v) + (1-alpha) * 1/(k + rank_b)

        TODO: Implement this method

        Steps:
        1. For each result in vector_results:
           - Add alpha * 1/(rrf_k + rank + 1) to its score
        2. For each result in bm25_results:
           - Add (1-alpha) * 1/(rrf_k + rank + 1) to its score
        3. Return dict mapping chunk_id to combined score
        """
        # Your code here
        pass

    def search(
        self,
        query_embedding: np.ndarray | None = None,
        query_text: str | None = None,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[SearchResult]:
        """Search using both vector and lexical methods.

        TODO: Implement this method

        Steps:
        1. Get vector results (if query_embedding provided)
        2. Get BM25 results (if query_text provided)
        3. Combine using _rrf_combine
        4. Sort by combined score, take top k
        5. Build SearchResult objects from stored chunks
        """
        # Your code here
        pass

    def delete(self, chunk_ids: list[str]) -> int:
        """Delete chunks from both indexes.

        TODO: Implement this method

        Steps:
        1. Remove from self._chunks
        2. Delete from vector_index
        3. Delete from bm25_index
        4. Return count of deleted items
        """
        # Your code here
        pass

    def upsert(self, chunks: list[Chunk]) -> None:
        """Update or insert chunks.

        TODO: Implement this method

        Steps:
        1. Find chunks that already exist (by ID)
        2. Delete existing versions
        3. Add all chunks
        """
        # Your code here
        pass

    def get(self, chunk_id: str) -> Chunk | None:
        """Get a chunk by ID."""
        return self._chunks.get(chunk_id)
