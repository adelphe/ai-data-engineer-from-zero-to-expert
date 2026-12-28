"""Solution for Lab 2.4: Chunking Strategies."""

from typing import Any

from aide.chunk import (
    Chunk,
    FixedChunker,
    RecursiveChunker,
    SemanticChunker,
    StructureAwareChunker,
)
from aide.chunk.base import generate_chunk_id as base_generate_id
from aide.parse import ParsedDocument


def chunk_fixed(
    text: str,
    document_id: str,
    chunk_size: int = 512,
    overlap: int = 50,
) -> list[Chunk]:
    """Split text into fixed-size chunks."""
    chunker = FixedChunker(chunk_size=chunk_size, overlap=overlap)
    return chunker.chunk(text, document_id)


def chunk_recursive(
    text: str,
    document_id: str,
    chunk_size: int = 512,
    overlap: int = 50,
) -> list[Chunk]:
    """Split text using recursive separators."""
    chunker = RecursiveChunker(chunk_size=chunk_size, overlap=overlap)
    return chunker.chunk(text, document_id)


def chunk_semantic(
    text: str,
    document_id: str,
    chunk_size: int = 512,
) -> list[Chunk]:
    """Split text at sentence boundaries."""
    chunker = SemanticChunker(chunk_size=chunk_size)
    return chunker.chunk(text, document_id)


def chunk_structure(
    document: ParsedDocument,
    chunk_size: int = 512,
) -> list[Chunk]:
    """Chunk document respecting structure."""
    chunker = StructureAwareChunker(chunk_size=chunk_size)
    return chunker.chunk_document(document)


def generate_chunk_id(document_id: str, chunk_index: int) -> str:
    """Generate a deterministic chunk ID."""
    return base_generate_id(document_id, chunk_index)


def compare_chunkers(
    text: str,
    document_id: str,
    chunk_size: int = 512,
) -> dict[str, dict[str, Any]]:
    """Compare different chunking strategies."""
    strategies = {
        "fixed": chunk_fixed(text, document_id, chunk_size=chunk_size),
        "recursive": chunk_recursive(text, document_id, chunk_size=chunk_size),
        "semantic": chunk_semantic(text, document_id, chunk_size=chunk_size),
    }

    stats = {}
    for name, chunks in strategies.items():
        if chunks:
            sizes = [len(c.text) for c in chunks]
            stats[name] = {
                "num_chunks": len(chunks),
                "avg_size": sum(sizes) / len(sizes),
                "min_size": min(sizes),
                "max_size": max(sizes),
            }
        else:
            stats[name] = {
                "num_chunks": 0,
                "avg_size": 0,
                "min_size": 0,
                "max_size": 0,
            }

    return stats


if __name__ == "__main__":
    text = "This is a test document. " * 50
    stats = compare_chunkers(text, "doc-1", chunk_size=200)

    print("Chunking Comparison")
    print("=" * 40)
    for name, data in stats.items():
        print(f"{name}: {data['num_chunks']} chunks, avg {data['avg_size']:.0f} chars")
