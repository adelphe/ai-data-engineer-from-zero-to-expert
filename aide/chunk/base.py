"""Base classes for chunking.

This module defines the common interface for chunkers and
the data structures for chunks.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any, Protocol


@dataclass
class ChunkMetadata:
    """Metadata for a chunk.

    Tracks the chunk's position, source, and relationship to other chunks.
    """

    document_id: str
    document_title: str = ""
    source: str = ""
    section_id: str | None = None
    section_title: str | None = None
    chunk_index: int = 0
    total_chunks: int = 0
    start_char: int = 0
    end_char: int = 0
    parent_chunk_id: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class Chunk:
    """A chunk of text from a document.

    Chunks are the atomic units for embedding and retrieval.
    Each chunk has a stable ID based on its content and position.
    """

    id: str
    text: str
    metadata: ChunkMetadata

    @property
    def content_hash(self) -> str:
        """Compute content hash for change detection."""
        return hashlib.sha256(self.text.encode()).hexdigest()[:16]

    @property
    def word_count(self) -> int:
        """Count words in the chunk."""
        return len(self.text.split())

    @property
    def char_count(self) -> int:
        """Count characters in the chunk."""
        return len(self.text)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "text": self.text,
            "content_hash": self.content_hash,
            "metadata": {
                "document_id": self.metadata.document_id,
                "document_title": self.metadata.document_title,
                "source": self.metadata.source,
                "section_id": self.metadata.section_id,
                "section_title": self.metadata.section_title,
                "chunk_index": self.metadata.chunk_index,
                "total_chunks": self.metadata.total_chunks,
                "start_char": self.metadata.start_char,
                "end_char": self.metadata.end_char,
                "parent_chunk_id": self.metadata.parent_chunk_id,
            },
        }


@dataclass
class ChunkConfig:
    """Configuration for chunking.

    Controls chunk size, overlap, and behavior.
    """

    chunk_size: int = 512  # Target chunk size in characters
    chunk_overlap: int = 50  # Overlap between chunks
    min_chunk_size: int = 100  # Minimum chunk size
    max_chunk_size: int = 1024  # Maximum chunk size
    preserve_sentences: bool = True  # Try to break at sentence boundaries
    preserve_paragraphs: bool = True  # Try to break at paragraph boundaries
    include_metadata: bool = True  # Include metadata in chunks


def generate_chunk_id(
    document_id: str,
    chunk_index: int,
    content_prefix: str = "",
) -> str:
    """Generate a stable chunk ID.

    The ID is based on document ID and chunk index, optionally
    including a content hash prefix for extra uniqueness.

    Args:
        document_id: Parent document ID.
        chunk_index: Index of this chunk within the document.
        content_prefix: Optional content hash prefix.

    Returns:
        Stable chunk ID.
    """
    base = f"{document_id}:chunk-{chunk_index:04d}"
    if content_prefix:
        base = f"{base}:{content_prefix[:8]}"
    return base


class Chunker(Protocol):
    """Protocol for text chunkers.

    All chunkers must implement this protocol to work with the pipeline.
    """

    @property
    def config(self) -> ChunkConfig:
        """Return the chunker configuration."""
        ...

    def chunk(
        self,
        text: str,
        document_id: str,
        metadata: dict[str, Any] | None = None,
    ) -> list[Chunk]:
        """Split text into chunks.

        Args:
            text: Text to chunk.
            document_id: ID of the source document.
            metadata: Optional metadata to include in chunks.

        Returns:
            List of Chunk objects.
        """
        ...
