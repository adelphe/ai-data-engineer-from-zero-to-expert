"""BM25 lexical search index.

BM25 (Best Matching 25) is a bag-of-words retrieval function that ranks
documents based on query term frequency. It's the foundation of most
traditional search engines.

Key concepts:
- TF (Term Frequency): How often a term appears in a document
- IDF (Inverse Document Frequency): Rarity of a term across all documents
- Document length normalization: Longer docs shouldn't be unfairly penalized

Formula: score(D, Q) = Σ IDF(qi) * (f(qi, D) * (k1 + 1)) / (f(qi, D) + k1 * (1 - b + b * |D|/avgdl))

Where:
- k1 = term frequency saturation parameter (default 1.5)
- b = length normalization parameter (default 0.75)
"""

from typing import Any

from rank_bm25 import BM25Okapi


class BM25Index:
    """BM25 lexical search index.

    Uses the rank_bm25 library for efficient BM25 scoring.

    Example:
        >>> index = BM25Index()
        >>> index.add(["hello world", "foo bar"], ["id1", "id2"])
        >>> results = index.search("hello", k=10)
    """

    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        """Initialize the BM25 index.

        Args:
            k1: Term frequency saturation (default 1.5)
            b: Length normalization (default 0.75, 0 = no normalization)
        """
        self.k1 = k1
        self.b = b

        # Storage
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
        """Rebuild the BM25 index from stored documents."""
        if not self._tokenized:
            self._bm25 = None
            return

        self._bm25 = BM25Okapi(
            self._tokenized,
            k1=self.k1,
            b=self.b,
        )

    def add(
        self,
        texts: list[str],
        ids: list[str],
        metadata: list[dict[str, Any]] | None = None,
    ) -> None:
        """Add documents to the index.

        Args:
            texts: List of document texts
            ids: List of unique IDs
            metadata: Optional list of metadata dicts
        """
        if not texts:
            return

        for i, (text, id_) in enumerate(zip(texts, ids)):
            self._texts.append(text)
            self._ids.append(id_)
            self._tokenized.append(self._tokenize(text))
            if metadata:
                self._metadata.append(metadata[i])
            else:
                self._metadata.append({})

        self._rebuild_index()

    def search(
        self,
        query: str,
        k: int = 10,
        filters: dict[str, Any] | None = None,
    ) -> list[tuple[str, float]]:
        """Search for documents matching the query.

        Args:
            query: Search query string
            k: Number of results to return
            filters: Optional metadata filters

        Returns:
            List of (id, score) tuples, sorted by score descending
        """
        if self._bm25 is None or not self._ids:
            return []

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        scores = self._bm25.get_scores(query_tokens)

        # Apply filters
        if filters:
            for i, meta in enumerate(self._metadata):
                for key, value in filters.items():
                    if meta.get(key) != value:
                        scores[i] = -1  # Exclude from results

        # Get top-k
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)
        top_indices = top_indices[:k]

        results = []
        for idx in top_indices:
            if scores[idx] > 0:
                results.append((self._ids[idx], float(scores[idx])))

        return results

    def delete(self, ids: list[str]) -> int:
        """Delete documents by ID."""
        if not ids:
            return 0

        ids_to_delete = set(ids)
        keep_mask = [id_ not in ids_to_delete for id_ in self._ids]

        if not any(keep_mask):
            deleted = len(self._ids)
            self._texts = []
            self._ids = []
            self._metadata = []
            self._tokenized = []
            self._bm25 = None
            return deleted

        deleted = sum(1 for keep in keep_mask if not keep)

        self._texts = [t for t, keep in zip(self._texts, keep_mask) if keep]
        self._ids = [i for i, keep in zip(self._ids, keep_mask) if keep]
        self._metadata = [m for m, keep in zip(self._metadata, keep_mask) if keep]
        self._tokenized = [t for t, keep in zip(self._tokenized, keep_mask) if keep]

        self._rebuild_index()

        return deleted
