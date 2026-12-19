"""Solution for Lab 2.6 — Hybrid Retrieval.

This is the reference implementation.
"""

from dataclasses import dataclass, field
from typing import Any

import numpy as np
from rank_bm25 import BM25Okapi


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


class BruteForceIndex:
    """Exact nearest neighbor search."""

    def __init__(self, dimension: int, metric: str = "cosine") -> None:
        self._dimension = dimension
        self._metric = metric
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
        if len(embeddings) == 0:
            return

        embeddings = np.array(embeddings, dtype=np.float32)
        if embeddings.ndim == 1:
            embeddings = embeddings.reshape(1, -1)

        # Normalize for cosine
        if self._metric == "cosine":
            norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
            norms = np.maximum(norms, 1e-10)
            embeddings = embeddings / norms

        if self._embeddings is None:
            self._embeddings = embeddings
        else:
            self._embeddings = np.vstack([self._embeddings, embeddings])

        self._ids.extend(ids)
        self._metadata.extend(metadata if metadata else [{} for _ in ids])

    def search(
        self,
        query_embedding: np.ndarray,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[tuple[str, float]]:
        if self._embeddings is None or len(self._ids) == 0:
            return []

        query = np.array(query_embedding, dtype=np.float32)
        if query.ndim == 1:
            query = query.reshape(1, -1)

        if self._metric == "cosine":
            norm = np.linalg.norm(query)
            if norm > 1e-10:
                query = query / norm

        scores = (self._embeddings @ query.T).flatten()

        if filters:
            for i, meta in enumerate(self._metadata):
                for key, value in filters.items():
                    if meta.get(key) != value:
                        scores[i] = -np.inf
                        break

        k = min(k, len(self._ids))
        top_indices = np.argsort(scores)[::-1][:k]

        return [(self._ids[i], float(scores[i])) for i in top_indices if scores[i] > -np.inf]

    def delete(self, ids: list[str]) -> int:
        if not ids or self._embeddings is None:
            return 0

        ids_to_delete = set(ids)
        keep_mask = [i not in ids_to_delete for i in self._ids]

        if not any(keep_mask):
            deleted = len(self._ids)
            self._embeddings = None
            self._ids = []
            self._metadata = []
            return deleted

        deleted = sum(1 for keep in keep_mask if not keep)
        self._embeddings = self._embeddings[keep_mask]
        self._ids = [i for i, keep in zip(self._ids, keep_mask) if keep]
        self._metadata = [m for m, keep in zip(self._metadata, keep_mask) if keep]
        return deleted


class BM25Index:
    """BM25 lexical search index."""

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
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
        return text.lower().split()

    def _rebuild_index(self) -> None:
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
        for i, (text, id_) in enumerate(zip(texts, ids)):
            self._texts.append(text)
            self._ids.append(id_)
            self._tokenized.append(self._tokenize(text))
            self._metadata.append(metadata[i] if metadata else {})
        self._rebuild_index()

    def search(
        self,
        query: str,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[tuple[str, float]]:
        if self._bm25 is None or not self._ids:
            return []

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        scores = self._bm25.get_scores(query_tokens)

        if filters:
            for i, meta in enumerate(self._metadata):
                for key, value in filters.items():
                    if meta.get(key) != value:
                        scores[i] = -1
                        break

        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
        return [(self._ids[i], float(scores[i])) for i in top_indices if scores[i] > 0]

    def delete(self, ids: list[str]) -> int:
        if not ids:
            return 0

        ids_to_delete = set(ids)
        keep_mask = [i not in ids_to_delete for i in self._ids]

        deleted = sum(1 for keep in keep_mask if not keep)
        self._texts = [t for t, keep in zip(self._texts, keep_mask) if keep]
        self._ids = [i for i, keep in zip(self._ids, keep_mask) if keep]
        self._metadata = [m for m, keep in zip(self._metadata, keep_mask) if keep]
        self._tokenized = [t for t, keep in zip(self._tokenized, keep_mask) if keep]
        self._rebuild_index()
        return deleted


class HybridRetriever:
    """Hybrid retriever with RRF fusion."""

    def __init__(
        self,
        vector_index: BruteForceIndex,
        bm25_index: BM25Index,
        alpha: float = 0.5,
        rrf_k: int = 60,
    ) -> None:
        self.vector_index = vector_index
        self.bm25_index = bm25_index
        self.alpha = alpha
        self.rrf_k = rrf_k
        self._chunks: dict[str, Chunk] = {}

    @property
    def count(self) -> int:
        return len(self._chunks)

    def add(self, chunks: list[Chunk]) -> None:
        if not chunks:
            return

        for chunk in chunks:
            self._chunks[chunk.id] = chunk

        embeddings = np.array([c.embedding for c in chunks if c.embedding is not None])
        ids = [c.id for c in chunks if c.embedding is not None]
        metadata = [c.metadata for c in chunks if c.embedding is not None]

        if len(embeddings) > 0:
            self.vector_index.add(embeddings, ids, metadata)

        texts = [c.text for c in chunks]
        all_ids = [c.id for c in chunks]
        all_metadata = [c.metadata for c in chunks]
        self.bm25_index.add(texts, all_ids, all_metadata)

    def _rrf_combine(
        self,
        vector_results: list[tuple[str, float]],
        bm25_results: list[tuple[str, float]],
    ) -> dict[str, float]:
        scores: dict[str, float] = {}

        for rank, (chunk_id, _) in enumerate(vector_results):
            rrf_score = 1.0 / (self.rrf_k + rank + 1)
            scores[chunk_id] = scores.get(chunk_id, 0) + self.alpha * rrf_score

        for rank, (chunk_id, _) in enumerate(bm25_results):
            rrf_score = 1.0 / (self.rrf_k + rank + 1)
            scores[chunk_id] = scores.get(chunk_id, 0) + (1 - self.alpha) * rrf_score

        return scores

    def search(
        self,
        query_embedding: np.ndarray | None = None,
        query_text: str | None = None,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[SearchResult]:
        vector_results: list[tuple[str, float]] = []
        bm25_results: list[tuple[str, float]] = []

        fetch_k = k * 3

        if query_embedding is not None:
            vector_results = self.vector_index.search(query_embedding, k=fetch_k, filters=filters)

        if query_text:
            bm25_results = self.bm25_index.search(query_text, k=fetch_k, filters=filters)

        combined = self._rrf_combine(vector_results, bm25_results)
        sorted_ids = sorted(combined.keys(), key=lambda x: combined[x], reverse=True)[:k]

        results = []
        for chunk_id in sorted_ids:
            chunk = self._chunks.get(chunk_id)
            if chunk:
                results.append(
                    SearchResult(
                        chunk_id=chunk_id,
                        score=combined[chunk_id],
                        text=chunk.text,
                        metadata=chunk.metadata,
                    )
                )

        return results

    def delete(self, chunk_ids: list[str]) -> int:
        deleted = 0
        for chunk_id in chunk_ids:
            if chunk_id in self._chunks:
                del self._chunks[chunk_id]
                deleted += 1

        self.vector_index.delete(chunk_ids)
        self.bm25_index.delete(chunk_ids)
        return deleted

    def upsert(self, chunks: list[Chunk]) -> None:
        existing = [c.id for c in chunks if c.id in self._chunks]
        if existing:
            self.delete(existing)
        self.add(chunks)

    def get(self, chunk_id: str) -> Chunk | None:
        return self._chunks.get(chunk_id)
