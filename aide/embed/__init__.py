"""Embedding utilities for the AI Data Engineer course.

This module provides embedders for converting text to vectors.
The HashingEmbedder is deterministic and requires no model downloads.
"""

from .base import Embedder, EmbedderConfig
from .hashing import HashingEmbedder

__all__ = ["Embedder", "EmbedderConfig", "HashingEmbedder"]
