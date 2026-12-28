"""Chunking strategies for the AI Data Engineer course.

This module provides tools for splitting documents into chunks
suitable for embedding and retrieval:
- Fixed-size chunking
- Recursive (hierarchical) chunking
- Structure-aware chunking (respects sections)
- Semantic chunking (sentence boundaries)

Introduced in Module 2.4 (Chunking Strategies).
"""

from aide.chunk.base import (
    Chunk,
    ChunkConfig,
    ChunkMetadata,
    Chunker,
)
from aide.chunk.fixed import FixedChunker
from aide.chunk.recursive import RecursiveChunker
from aide.chunk.structure import StructureAwareChunker
from aide.chunk.semantic import SemanticChunker

__all__ = [
    # Base classes
    "Chunk",
    "ChunkConfig",
    "ChunkMetadata",
    "Chunker",
    # Chunkers
    "FixedChunker",
    "RecursiveChunker",
    "StructureAwareChunker",
    "SemanticChunker",
]
