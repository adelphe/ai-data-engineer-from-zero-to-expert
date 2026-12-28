"""Semantic chunker.

Splits text at sentence boundaries, ensuring chunks contain
complete sentences. Can optionally group similar sentences.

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


class SemanticChunker:
    """Chunk text at sentence boundaries.

    Splits text into sentences and groups them into chunks
    that respect sentence boundaries. Ensures no sentence
    is cut in the middle.

    Example:
        >>> chunker = SemanticChunker(chunk_size=200)
        >>> chunks = chunker.chunk("First sentence. Second sentence.", "doc-1")
    """

    # Sentence-ending patterns
    SENTENCE_ENDINGS = re.compile(
        r"(?<=[.!?])\s+(?=[A-Z])"  # Period/exclamation/question followed by capital
    )

    # Alternative: more aggressive sentence splitting
    SENTENCE_SPLIT = re.compile(
        r"(?<=[.!?])\s+"
    )

    def __init__(
        self,
        chunk_size: int = 512,
        overlap_sentences: int = 1,
        min_chunk_size: int = 100,
        aggressive_split: bool = False,
    ) -> None:
        """Initialize the semantic chunker.

        Args:
            chunk_size: Target size for each chunk in characters.
            overlap_sentences: Number of sentences to overlap.
            min_chunk_size: Minimum size for a chunk.
            aggressive_split: Use more aggressive sentence splitting.
        """
        self._config = ChunkConfig(
            chunk_size=chunk_size,
            chunk_overlap=0,  # We use sentence overlap instead
            min_chunk_size=min_chunk_size,
        )
        self._overlap_sentences = overlap_sentences
        self._aggressive_split = aggressive_split

    @property
    def config(self) -> ChunkConfig:
        return self._config

    def _split_sentences(self, text: str) -> list[str]:
        """Split text into sentences."""
        pattern = self.SENTENCE_SPLIT if self._aggressive_split else self.SENTENCE_ENDINGS

        # Split and clean
        sentences = pattern.split(text)
        sentences = [s.strip() for s in sentences if s.strip()]

        return sentences

    def _merge_sentences(
        self,
        sentences: list[str],
    ) -> list[tuple[str, int, int]]:
        """Merge sentences into chunks with positions."""
        if not sentences:
            return []

        chunks: list[tuple[str, int, int]] = []
        current_sentences: list[str] = []
        current_start = 0
        position = 0

        for i, sentence in enumerate(sentences):
            sentence_start = position
            sentence_end = position + len(sentence)

            # Would adding this sentence exceed chunk size?
            current_text = " ".join(current_sentences + [sentence])
            if current_sentences and len(current_text) > self._config.chunk_size:
                # Save current chunk
                chunk_text = " ".join(current_sentences)
                if chunk_text.strip():
                    chunks.append((chunk_text, current_start, position))

                # Start new chunk with overlap
                overlap_start = max(0, len(current_sentences) - self._overlap_sentences)
                current_sentences = current_sentences[overlap_start:] + [sentence]
                current_start = position - sum(len(s) + 1 for s in current_sentences[:-1])
            else:
                current_sentences.append(sentence)

            position = sentence_end + 1  # +1 for space

        # Don't forget the last chunk
        if current_sentences:
            chunk_text = " ".join(current_sentences)
            if chunk_text.strip():
                chunks.append((chunk_text, current_start, position))

        return chunks

    def chunk(
        self,
        text: str,
        document_id: str,
        metadata: dict[str, Any] | None = None,
    ) -> list[Chunk]:
        """Split text into chunks at sentence boundaries.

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

        # Split into sentences
        sentences = self._split_sentences(text)
        if not sentences:
            return []

        # Merge into chunks
        chunk_data = self._merge_sentences(sentences)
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
