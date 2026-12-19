"""Base classes for embedders."""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Protocol, cast

import numpy as np


@dataclass
class EmbedderConfig:
    """Configuration for an embedder."""

    dimension: int = 384
    normalize: bool = True
    batch_size: int = 32


class Embedder(Protocol):
    """Protocol for text embedders.

    All embedders must implement this protocol to be used interchangeably.
    """

    @property
    def dimension(self) -> int:
        """Return the embedding dimension."""
        ...

    @property
    def model_id(self) -> str:
        """Return a unique identifier for this embedder/model."""
        ...

    def embed(self, texts: list[str]) -> np.ndarray:
        """Embed a list of texts.

        Args:
            texts: List of strings to embed.

        Returns:
            numpy array of shape (len(texts), dimension).
        """
        ...

    def embed_single(self, text: str) -> np.ndarray:
        """Embed a single text.

        Args:
            text: String to embed.

        Returns:
            numpy array of shape (dimension,).
        """
        ...


class BaseEmbedder(ABC):
    """Abstract base class for embedders with common functionality."""

    def __init__(self, config: EmbedderConfig | None = None) -> None:
        self.config = config or EmbedderConfig()

    @property
    @abstractmethod
    def dimension(self) -> int:
        """Return the embedding dimension."""
        ...

    @property
    @abstractmethod
    def model_id(self) -> str:
        """Return a unique identifier for this embedder/model."""
        ...

    @abstractmethod
    def embed(self, texts: list[str]) -> np.ndarray:
        """Embed a list of texts."""
        ...

    def embed_single(self, text: str) -> np.ndarray:
        """Embed a single text."""
        return cast(np.ndarray, self.embed([text])[0])

    def _normalize(self, embeddings: np.ndarray) -> np.ndarray:
        """Normalize embeddings to unit length."""
        if not self.config.normalize:
            return embeddings
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        norms = np.maximum(norms, 1e-10)  # Avoid division by zero
        return cast(np.ndarray, embeddings / norms)
