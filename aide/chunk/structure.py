"""Structure-aware chunker.

Respects document structure (sections, headings) when chunking.
Each section becomes its own chunk or is split further if too large.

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
from aide.chunk.recursive import RecursiveChunker
from aide.parse import ParsedDocument, Section


class StructureAwareChunker:
    """Chunk documents respecting their structure.

    Uses document sections (headings) as natural chunk boundaries.
    Sections that are too large are split using recursive chunking.
    Sections that are too small may be merged with siblings.

    Example:
        >>> chunker = StructureAwareChunker(chunk_size=500)
        >>> chunks = chunker.chunk_document(parsed_doc)
    """

    def __init__(
        self,
        chunk_size: int = 512,
        overlap: int = 50,
        min_chunk_size: int = 100,
        include_heading: bool = True,
    ) -> None:
        """Initialize the structure-aware chunker.

        Args:
            chunk_size: Target size for each chunk.
            overlap: Overlap between chunks (when splitting sections).
            min_chunk_size: Minimum size for a chunk.
            include_heading: Include section heading in chunk text.
        """
        self._config = ChunkConfig(
            chunk_size=chunk_size,
            chunk_overlap=overlap,
            min_chunk_size=min_chunk_size,
        )
        self._include_heading = include_heading
        self._recursive_chunker = RecursiveChunker(
            chunk_size=chunk_size,
            overlap=overlap,
            min_chunk_size=min_chunk_size,
        )

    @property
    def config(self) -> ChunkConfig:
        return self._config

    def chunk_document(
        self,
        document: ParsedDocument,
    ) -> list[Chunk]:
        """Chunk a parsed document respecting its structure.

        Args:
            document: Parsed document with sections.

        Returns:
            List of Chunk objects.
        """
        if not document.sections:
            # No sections - fall back to recursive chunking
            return self.chunk(
                document.text,
                document.id,
                {"title": document.title, "source": document.source},
            )

        chunks: list[Chunk] = []
        chunk_index = 0

        for section in document.sections:
            # Build section text
            section_text = section.content
            if self._include_heading and section.title:
                section_text = f"{section.title}\n\n{section_text}"

            if not section_text.strip():
                continue

            # Check if section needs splitting
            if len(section_text) <= self._config.chunk_size:
                # Section fits in one chunk
                chunk_id = generate_chunk_id(document.id, chunk_index)
                chunk_metadata = ChunkMetadata(
                    document_id=document.id,
                    document_title=document.title,
                    source=document.source,
                    section_id=section.id,
                    section_title=section.title,
                    chunk_index=chunk_index,
                    total_chunks=0,  # Will update later
                )
                chunks.append(Chunk(
                    id=chunk_id,
                    text=section_text.strip(),
                    metadata=chunk_metadata,
                ))
                chunk_index += 1
            else:
                # Section too large - split recursively
                sub_chunks = self._recursive_chunker.chunk(
                    section_text,
                    document.id,
                    {"title": document.title, "source": document.source},
                )

                for sub_chunk in sub_chunks:
                    # Update metadata
                    sub_chunk.id = generate_chunk_id(document.id, chunk_index)
                    sub_chunk.metadata.section_id = section.id
                    sub_chunk.metadata.section_title = section.title
                    sub_chunk.metadata.chunk_index = chunk_index
                    chunks.append(sub_chunk)
                    chunk_index += 1

        # Update total_chunks
        total = len(chunks)
        for chunk in chunks:
            chunk.metadata.total_chunks = total

        return chunks

    def chunk(
        self,
        text: str,
        document_id: str,
        metadata: dict[str, Any] | None = None,
    ) -> list[Chunk]:
        """Split plain text into chunks (fallback).

        Args:
            text: Text to chunk.
            document_id: ID of the source document.
            metadata: Optional metadata.

        Returns:
            List of Chunk objects.
        """
        # Fall back to recursive chunking for plain text
        return self._recursive_chunker.chunk(text, document_id, metadata)
