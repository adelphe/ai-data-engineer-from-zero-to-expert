"""Fixed-size chunker.

Splits text into chunks of a fixed size with optional overlap.
Simple but effective for uniform content.

Introduced in Module 2.4 (Chunking Strategies).
"""

from __future__ import annotations

from typing import Any

from aide.chunk.base import (
    Chunk,
    ChunkConfig,
    ChunkMetadata,
    generate_chunk_id,
)


class FixedChunker:
    """Split text into fixed-size chunks.

    The simplest chunking strategy: divide text into chunks of a
    specified size with overlap. Does not respect sentence or
    paragraph boundaries.

    Example:
        >>> chunker = FixedChunker(chunk_size=100, overlap=20)
        >>> chunks = chunker.chunk("Long text here...", "doc-1")
        >>> len(chunks)
        5
    """

    def __init__(
        self,
        chunk_size: int = 512,
        overlap: int = 50,
        min_chunk_size: int = 50,
    ) -> None:
        """Initialize the fixed chunker.

        Args:
            chunk_size: Target size for each chunk in characters.
            overlap: Number of overlapping characters between chunks.
            min_chunk_size: Minimum size for a chunk (last chunk).
        """
        self._config = ChunkConfig(
            chunk_size=chunk_size,
            chunk_overlap=overlap,
            min_chunk_size=min_chunk_size,
        )

    @property
    def config(self) -> ChunkConfig:
        return self._config

    def chunk(
        self,
        text: str,
        document_id: str,
        metadata: dict[str, Any] | None = None,
    ) -> list[Chunk]:
        """Split text into fixed-size chunks.

        Args:
            text: Text to chunk.
            document_id: ID of the source document.
            metadata: Optional metadata to include.

        Returns:
            List of Chunk objects.
        """
        if not text or not text.strip():
            return []

        metadata = metadata or {}
        chunks: list[Chunk] = []
        step = self._config.chunk_size - self._config.chunk_overlap

        # Calculate positions
        positions: list[tuple[int, int]] = []
        pos = 0
        while pos < len(text):
            end = min(pos + self._config.chunk_size, len(text))
            positions.append((pos, end))
            pos += step
            if pos >= len(text):
                break

        # Handle last chunk that might be too small
        if positions and (positions[-1][1] - positions[-1][0]) < self._config.min_chunk_size:
            if len(positions) > 1:
                # Merge with previous chunk
                prev_start, _ = positions[-2]
                _, last_end = positions[-1]
                positions = positions[:-2] + [(prev_start, last_end)]

        total_chunks = len(positions)

        # Create chunks
        for idx, (start, end) in enumerate(positions):
            chunk_text = text[start:end].strip()
            if not chunk_text:
                continue

            chunk_id = generate_chunk_id(document_id, idx)
            chunk_metadata = ChunkMetadata(
                document_id=document_id,
                document_title=metadata.get("title", ""),
                source=metadata.get("source", ""),
                chunk_index=idx,
                total_chunks=total_chunks,
                start_char=start,
                end_char=end,
            )

            chunks.append(Chunk(id=chunk_id, text=chunk_text, metadata=chunk_metadata))

        return chunks
