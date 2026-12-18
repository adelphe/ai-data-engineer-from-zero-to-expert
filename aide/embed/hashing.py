"""Deterministic hashing embedder for testing.

The HashingEmbedder creates embeddings using hash functions instead of
neural networks. This provides:
- Deterministic output (same text = same embedding)
- No model downloads required
- Fast execution
- Offline operation

Use this for all graded tests. Use SentenceTransformerEmbedder for
real applications.
"""

import hashlib
from typing import Literal

import numpy as np

from .base import BaseEmbedder, EmbedderConfig


class HashingEmbedder(BaseEmbedder):
    """Deterministic embedder using hash functions.

    Creates embeddings by hashing text and using the hash bytes to seed
    a random number generator for the embedding vector. This ensures
    identical texts always produce identical embeddings.

    Example:
        >>> embedder = HashingEmbedder(dimension=384)
        >>> embedding = embedder.embed_single("Hello world")
        >>> embedding.shape
        (384,)

        >>> # Same text = same embedding
        >>> embedding2 = embedder.embed_single("Hello world")
        >>> np.allclose(embedding, embedding2)
        True
    """

    def __init__(
        self,
        dimension: int = 384,
        seed: int = 42,
        hash_algorithm: Literal["sha256", "md5"] = "sha256",
        normalize: bool = True,
    ) -> None:
        """Initialize the hashing embedder.

        Args:
            dimension: Output embedding dimension (default 384 to match MiniLM).
            seed: Base seed for reproducibility.
            hash_algorithm: Hash function to use.
            normalize: Whether to normalize embeddings to unit length.
        """
        config = EmbedderConfig(dimension=dimension, normalize=normalize)
        super().__init__(config)
        self._dimension = dimension
        self._seed = seed
        self._hash_algorithm = hash_algorithm

    @property
    def dimension(self) -> int:
        return self._dimension

    @property
    def model_id(self) -> str:
        return f"hashing-{self._hash_algorithm}-dim{self._dimension}-seed{self._seed}"

    def _text_to_seed(self, text: str) -> int:
        """Convert text to a seed using hashing."""
        if self._hash_algorithm == "sha256":
            h = hashlib.sha256(text.encode("utf-8")).digest()
        else:
            h = hashlib.md5(text.encode("utf-8")).digest()
        # Use first 8 bytes as seed
        return int.from_bytes(h[:8], byteorder="big") ^ self._seed

    def embed(self, texts: list[str]) -> np.ndarray:
        """Embed a list of texts deterministically.

        Args:
            texts: List of strings to embed.

        Returns:
            numpy array of shape (len(texts), dimension).
        """
        embeddings = np.zeros((len(texts), self._dimension), dtype=np.float32)

        for i, text in enumerate(texts):
            # Get deterministic seed from text
            seed = self._text_to_seed(text)
            rng = np.random.default_rng(seed)

            # Generate embedding from normal distribution
            embeddings[i] = rng.standard_normal(self._dimension).astype(np.float32)

        return self._normalize(embeddings)
