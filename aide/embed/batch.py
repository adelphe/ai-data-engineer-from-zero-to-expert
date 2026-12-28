"""Batching utilities for efficient embedding.

When embedding large numbers of texts, batching improves efficiency
by reducing API overhead and maximizing GPU utilization.
"""

from dataclasses import dataclass
from typing import Iterator, cast

import numpy as np

from .base import Embedder


@dataclass
class EmbeddingResult:
    """Result of an embedding operation with metadata."""

    embeddings: np.ndarray
    doc_ids: list[str]
    num_batches: int
    total_texts: int


def batch_texts(
    texts: list[str],
    batch_size: int,
) -> Iterator[list[str]]:
    """Split texts into batches.

    Args:
        texts: List of texts to batch.
        batch_size: Maximum texts per batch.

    Yields:
        Lists of texts, each with at most batch_size items.

    Example:
        >>> texts = ["a", "b", "c", "d", "e"]
        >>> list(batch_texts(texts, 2))
        [['a', 'b'], ['c', 'd'], ['e']]
    """
    for i in range(0, len(texts), batch_size):
        yield texts[i : i + batch_size]


class BatchingEmbedder:
    """Embedder wrapper that handles batching automatically.

    Splits large embedding requests into batches of configurable size,
    which helps with memory management and API rate limits.

    Example:
        >>> from aide.embed import HashingEmbedder
        >>> base = HashingEmbedder(dimension=384)
        >>> embedder = BatchingEmbedder(base, batch_size=32)
        >>> texts = ["text" + str(i) for i in range(100)]
        >>> embeddings = embedder.embed(texts)
        >>> embeddings.shape
        (100, 384)
    """

    def __init__(
        self,
        base_embedder: Embedder,
        batch_size: int = 32,
        show_progress: bool = False,
    ) -> None:
        """Initialize the batching embedder.

        Args:
            base_embedder: Underlying embedder to use.
            batch_size: Maximum texts per batch.
            show_progress: Whether to print progress info.
        """
        self._base = base_embedder
        self._batch_size = batch_size
        self._show_progress = show_progress

    @property
    def dimension(self) -> int:
        """Return the embedding dimension."""
        return self._base.dimension

    @property
    def model_id(self) -> str:
        """Return the base model ID."""
        return self._base.model_id

    @property
    def batch_size(self) -> int:
        """Return the batch size."""
        return self._batch_size

    def embed(self, texts: list[str]) -> np.ndarray:
        """Embed texts in batches.

        Args:
            texts: List of texts to embed.

        Returns:
            numpy array of shape (len(texts), dimension).
        """
        if not texts:
            return np.zeros((0, self.dimension), dtype=np.float32)

        all_embeddings: list[np.ndarray] = []
        num_batches = (len(texts) + self._batch_size - 1) // self._batch_size

        for i, batch in enumerate(batch_texts(texts, self._batch_size)):
            if self._show_progress:
                print(f"Batch {i + 1}/{num_batches}: {len(batch)} texts")

            batch_embeddings = self._base.embed(batch)
            all_embeddings.append(batch_embeddings)

        return cast(np.ndarray, np.vstack(all_embeddings))

    def embed_single(self, text: str) -> np.ndarray:
        """Embed a single text.

        Args:
            text: Text to embed.

        Returns:
            numpy array of shape (dimension,).
        """
        return cast(np.ndarray, self.embed([text])[0])

    def embed_with_result(
        self,
        texts: list[str],
        doc_ids: list[str] | None = None,
    ) -> EmbeddingResult:
        """Embed texts and return detailed result.

        Args:
            texts: List of texts to embed.
            doc_ids: Optional list of document IDs.

        Returns:
            EmbeddingResult with embeddings and metadata.
        """
        if doc_ids is None:
            doc_ids = [str(i) for i in range(len(texts))]

        embeddings = self.embed(texts)
        num_batches = (len(texts) + self._batch_size - 1) // self._batch_size

        return EmbeddingResult(
            embeddings=embeddings,
            doc_ids=doc_ids,
            num_batches=num_batches,
            total_texts=len(texts),
        )


def estimate_batches(num_texts: int, batch_size: int) -> int:
    """Estimate the number of batches needed.

    Args:
        num_texts: Total number of texts.
        batch_size: Texts per batch.

    Returns:
        Number of batches.

    Example:
        >>> estimate_batches(100, 32)
        4
        >>> estimate_batches(64, 32)
        2
    """
    return (num_texts + batch_size - 1) // batch_size
