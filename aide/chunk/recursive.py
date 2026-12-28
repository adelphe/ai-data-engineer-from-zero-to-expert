"""Recursive (hierarchical) chunker.

Splits text using a hierarchy of separators, trying larger breaks
first (paragraphs), then smaller (sentences), then characters.

Introduced in Module 2.4 (Chunking Strategies).
"""

from __future__ import annotations

import re
from typing import Any

from aide.chunk.base import (
    Chunk,
    ChunkConfig,
    ChunkMetadata,
    generate_chunk_id,
)


class RecursiveChunker:
    """Split text using recursive separators.

    Tries to split at natural boundaries:
    1. Double newlines (paragraphs)
    2. Single newlines
    3. Sentence endings (. ! ?)
    4. Other punctuation (, ; :)
    5. Spaces
    6. Characters (last resort)

    Example:
        >>> chunker = RecursiveChunker(chunk_size=200)
        >>> chunks = chunker.chunk("Paragraph one.\\n\\nParagraph two.", "doc-1")
    """

    # Separators in order of preference
    DEFAULT_SEPARATORS = [
        "\n\n",  # Paragraphs
        "\n",  # Lines
        ". ",  # Sentences
        "! ",
        "? ",
        "; ",  # Clauses
        ", ",
        " ",  # Words
        "",  # Characters
    ]

    def __init__(
        self,
        chunk_size: int = 512,
        overlap: int = 50,
        separators: list[str] | None = None,
        min_chunk_size: int = 100,
    ) -> None:
        """Initialize the recursive chunker.

        Args:
            chunk_size: Target size for each chunk.
            overlap: Overlap between chunks.
            separators: Custom separator hierarchy.
            min_chunk_size: Minimum size for a chunk.
        """
        self._config = ChunkConfig(
            chunk_size=chunk_size,
            chunk_overlap=overlap,
            min_chunk_size=min_chunk_size,
        )
        self._separators = separators or self.DEFAULT_SEPARATORS

    @property
    def config(self) -> ChunkConfig:
        return self._config

    def _split_text(
        self,
        text: str,
        separators: list[str],
    ) -> list[str]:
        """Recursively split text using separators."""
        if not separators:
            # Base case: split by characters
            return list(text)

        separator = separators[0]
        remaining_separators = separators[1:]

        if separator == "":
            # Character-level split
            return list(text)

        # Split by current separator
        splits = text.split(separator)

        # Process each split
        result: list[str] = []
        for split in splits:
            if not split:
                continue

            # Add separator back (except for first)
            if result:
                split_with_sep = separator + split
            else:
                split_with_sep = split

            if len(split_with_sep) <= self._config.chunk_size:
                result.append(split_with_sep)
            else:
                # Need to split further
                sub_splits = self._split_text(split_with_sep, remaining_separators)
                result.extend(sub_splits)

        return result

    def _merge_splits(
        self,
        splits: list[str],
    ) -> list[tuple[str, int, int]]:
        """Merge splits into chunks with positions."""
        chunks: list[tuple[str, int, int]] = []
        current_chunk = ""
        current_start = 0
        position = 0

        for split in splits:
            if not split:
                continue

            # Would adding this split exceed chunk size?
            if current_chunk and len(current_chunk) + len(split) > self._config.chunk_size:
                # Save current chunk
                if current_chunk.strip():
                    chunks.append((
                        current_chunk.strip(),
                        current_start,
                        position,
                    ))
                # Start new chunk with overlap
                overlap_start = max(0, len(current_chunk) - self._config.chunk_overlap)
                current_chunk = current_chunk[overlap_start:] + split
                current_start = position - (len(current_chunk) - len(split))
            else:
                current_chunk += split

            position += len(split)

        # Don't forget the last chunk
        if current_chunk.strip():
            chunks.append((current_chunk.strip(), current_start, position))

        return chunks

    def chunk(
        self,
        text: str,
        document_id: str,
        metadata: dict[str, Any] | None = None,
    ) -> list[Chunk]:
        """Split text into chunks using recursive separators.

        Args:
            text: Text to chunk.
            document_id: ID of the source document.
            metadata: Optional metadata.

        Returns:
            List of Chunk objects.
        """
        if not text or not text.strip():
            return []

        metadata = metadata or {}

        # Split recursively
        splits = self._split_text(text, self._separators)

        # Merge into chunks
        chunk_data = self._merge_splits(splits)
        total_chunks = len(chunk_data)

        # Create chunk objects
        chunks: list[Chunk] = []
        for idx, (chunk_text, start, end) in enumerate(chunk_data):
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
