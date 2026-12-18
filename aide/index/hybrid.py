"""Hybrid retriever combining vector and lexical search.

Hybrid search combines the strengths of:
- Vector search: Semantic similarity, handles synonyms and paraphrasing
- Lexical search: Exact matching, handles rare terms and proper nouns

The results are combined using Reciprocal Rank Fusion (RRF):
RRF(d) = Σ 1 / (k + rank(d))

Where k is a constant (default 60) that determines how much weight is
given to documents ranked lower in individual result lists.
"""

from typing import Any

import numpy as np

from .base import Chunk, SearchResult, VectorIndex
from .bm25 import BM25Index


class HybridRetriever:
    """Hybrid retriever combining vector and BM25 search.

    Uses Reciprocal Rank Fusion (RRF) to combine rankings from both
    indexes. The alpha parameter controls the weight balance.

    Example:
        >>> retriever = HybridRetriever(
        ...     vector_index=BruteForceIndex(384),
        ...     bm25_index=BM25Index(),
        ...     alpha=0.5,  # Equal weight to both
        ... )
        >>> retriever.add(chunks)
        >>> results = retriever.search(query_emb, "search text", k=10)
    """

    def __init__(
        self,
        vector_index: VectorIndex,
        bm25_index: BM25Index,
        alpha: float = 0.5,
        rrf_k: int = 60,
    ) -> None:
        """Initialize the hybrid retriever.

        Args:
            vector_index: Index for vector similarity search
            bm25_index: Index for BM25 lexical search
            alpha: Weight for vector results (1-alpha for BM25)
            rrf_k: RRF ranking constant (higher = more equal weighting)
        """
        self.vector_index = vector_index
        self.bm25_index = bm25_index
        self.alpha = alpha
        self.rrf_k = rrf_k

        # Store chunk data for retrieval
        self._chunks: dict[str, Chunk] = {}

    @property
    def count(self) -> int:
        """Return the number of indexed chunks."""
        return len(self._chunks)

    def add(self, chunks: list[Chunk]) -> None:
        """Add chunks to both indexes.

        Args:
            chunks: List of Chunk objects with embeddings and text
        """
        if not chunks:
            return

        # Store chunks
        for chunk in chunks:
            self._chunks[chunk.id] = chunk

        # Add to vector index
        embeddings = np.array([c.embedding for c in chunks if c.embedding is not None])
        ids = [c.id for c in chunks if c.embedding is not None]
        metadata = [c.metadata for c in chunks if c.embedding is not None]

        if len(embeddings) > 0:
            self.vector_index.add(embeddings, ids, metadata)

        # Add to BM25 index
        texts = [c.text for c in chunks]
        all_ids = [c.id for c in chunks]
        all_metadata = [c.metadata for c in chunks]
        self.bm25_index.add(texts, all_ids, all_metadata)

    def search(
        self,
        query_embedding: np.ndarray | None = None,
        query_text: str | None = None,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[SearchResult]:
        """Search using both vector and lexical methods.

        Args:
            query_embedding: Vector for similarity search
            query_text: Text for BM25 search
            k: Number of results to return
            filters: Optional metadata filters

        Returns:
            List of SearchResult objects, sorted by combined score
        """
        vector_results: list[tuple[str, float]] = []
        bm25_results: list[tuple[str, float]] = []

        # Get more results from each index for better fusion
        fetch_k = k * 3

        if query_embedding is not None:
            vector_results = self.vector_index.search(
                query_embedding, k=fetch_k, filters=filters
            )

        if query_text:
            bm25_results = self.bm25_index.search(
                query_text, k=fetch_k, filters=filters
            )

        # Combine using RRF
        combined_scores = self._rrf_combine(vector_results, bm25_results)

        # Sort and limit
        sorted_ids = sorted(combined_scores.keys(), key=lambda x: combined_scores[x], reverse=True)
        sorted_ids = sorted_ids[:k]

        # Build results
        results = []
        for chunk_id in sorted_ids:
            chunk = self._chunks.get(chunk_id)
            if chunk:
                results.append(SearchResult(
                    chunk_id=chunk_id,
                    score=combined_scores[chunk_id],
                    text=chunk.text,
                    metadata=chunk.metadata,
                ))

        return results

    def _rrf_combine(
        self,
        vector_results: list[tuple[str, float]],
        bm25_results: list[tuple[str, float]],
    ) -> dict[str, float]:
        """Combine results using Reciprocal Rank Fusion.

        RRF score = alpha * RRF_vector + (1-alpha) * RRF_bm25
        RRF_rank = 1 / (k + rank)

        Args:
            vector_results: List of (id, score) from vector search
            bm25_results: List of (id, score) from BM25 search

        Returns:
            Dict mapping chunk_id to combined RRF score
        """
        scores: dict[str, float] = {}

        # Add vector RRF scores
        for rank, (chunk_id, _) in enumerate(vector_results):
            rrf_score = 1.0 / (self.rrf_k + rank + 1)
            scores[chunk_id] = scores.get(chunk_id, 0) + self.alpha * rrf_score

        # Add BM25 RRF scores
        for rank, (chunk_id, _) in enumerate(bm25_results):
            rrf_score = 1.0 / (self.rrf_k + rank + 1)
            scores[chunk_id] = scores.get(chunk_id, 0) + (1 - self.alpha) * rrf_score

        return scores

    def delete(self, chunk_ids: list[str]) -> int:
        """Delete chunks from both indexes.

        Args:
            chunk_ids: List of chunk IDs to delete

        Returns:
            Number of chunks deleted
        """
        if not chunk_ids:
            return 0

        # Delete from storage
        deleted = 0
        for chunk_id in chunk_ids:
            if chunk_id in self._chunks:
                del self._chunks[chunk_id]
                deleted += 1

        # Delete from indexes
        self.vector_index.delete(chunk_ids)
        self.bm25_index.delete(chunk_ids)

        return deleted

    def upsert(self, chunks: list[Chunk]) -> None:
        """Update or insert chunks.

        If a chunk ID already exists, it is replaced.

        Args:
            chunks: List of chunks to upsert
        """
        # Find existing IDs
        existing_ids = [c.id for c in chunks if c.id in self._chunks]

        # Delete existing
        if existing_ids:
            self.delete(existing_ids)

        # Add all
        self.add(chunks)

    def get(self, chunk_id: str) -> Chunk | None:
        """Get a chunk by ID."""
        return self._chunks.get(chunk_id)
