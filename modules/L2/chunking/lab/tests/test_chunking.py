"""Tests for Lab 2.4: Chunking Strategies."""

import pytest

from aide.chunk import Chunk, ChunkMetadata


# =============================================================================
# Fixed Chunker Tests (15 points)
# =============================================================================


def test_fixed_size() -> None:
    """Test fixed chunker respects size limit (10 points)."""
    from lab.chunker import chunk_fixed

    text = "A" * 1000  # 1000 characters
    chunks = chunk_fixed(text, "doc-1", chunk_size=200, overlap=0)

    assert len(chunks) == 5
    for chunk in chunks:
        assert len(chunk.text) <= 200


def test_fixed_overlap() -> None:
    """Test fixed chunker overlap (5 points)."""
    from lab.chunker import chunk_fixed

    text = "ABCDEFGHIJ" * 50  # 500 characters
    chunks = chunk_fixed(text, "doc-1", chunk_size=100, overlap=20)

    # With overlap, should have more chunks
    assert len(chunks) >= 5

    # Check overlap exists (last chars of chunk N appear in chunk N+1)
    if len(chunks) >= 2:
        assert chunks[0].text[-20:] == chunks[1].text[:20] or \
               chunks[0].text[-10:] in chunks[1].text[:30]


# =============================================================================
# Recursive Chunker Tests (20 points)
# =============================================================================


def test_recursive_separators() -> None:
    """Test recursive chunker uses separators (10 points)."""
    from lab.chunker import chunk_recursive

    text = "Para 1.\n\nPara 2.\n\nPara 3."
    chunks = chunk_recursive(text, "doc-1", chunk_size=100)

    # Should split at paragraphs
    assert len(chunks) >= 1
    # Each chunk should contain complete paragraphs when possible
    for chunk in chunks:
        assert "Para" in chunk.text


def test_recursive_size() -> None:
    """Test recursive chunker respects size (10 points)."""
    from lab.chunker import chunk_recursive

    text = "This is a sentence. " * 100
    chunks = chunk_recursive(text, "doc-1", chunk_size=200)

    for chunk in chunks:
        assert len(chunk.text) <= 300  # Allow some flexibility


# =============================================================================
# Semantic Chunker Tests (20 points)
# =============================================================================


def test_semantic_sentences() -> None:
    """Test semantic chunker keeps complete sentences (10 points)."""
    from lab.chunker import chunk_semantic

    text = "First sentence here. Second sentence here. Third sentence here."
    chunks = chunk_semantic(text, "doc-1", chunk_size=100)

    # Each chunk should end with sentence boundary
    for chunk in chunks:
        text_stripped = chunk.text.strip()
        assert text_stripped.endswith(".") or text_stripped.endswith("!") or \
               text_stripped.endswith("?") or text_stripped == ""


def test_semantic_groups() -> None:
    """Test semantic chunker groups sentences (10 points)."""
    from lab.chunker import chunk_semantic

    text = "Short. " * 20  # Many short sentences
    chunks = chunk_semantic(text, "doc-1", chunk_size=50)

    # Should group multiple sentences per chunk when they fit
    assert len(chunks) < 20


# =============================================================================
# Structure-Aware Chunker Tests (20 points)
# =============================================================================


def test_structure_sections() -> None:
    """Test structure-aware chunker uses sections (10 points)."""
    from lab.chunker import chunk_structure
    from aide.parse import ParsedDocument, Section, ContentType

    doc = ParsedDocument(
        id="doc-1",
        title="Test",
        source="test",
        content_type=ContentType.MARKDOWN,
        text="Section content",
        sections=[
            Section(id="s1", title="Section 1", content="Content one.", level=1),
            Section(id="s2", title="Section 2", content="Content two.", level=1),
        ],
    )

    chunks = chunk_structure(doc, chunk_size=500)

    # Should create chunks from sections
    assert len(chunks) >= 2
    # Check section metadata
    section_titles = [c.metadata.section_title for c in chunks]
    assert "Section 1" in section_titles or "Section 2" in section_titles


def test_structure_large() -> None:
    """Test structure-aware chunker splits large sections (10 points)."""
    from lab.chunker import chunk_structure
    from aide.parse import ParsedDocument, Section, ContentType

    doc = ParsedDocument(
        id="doc-1",
        title="Test",
        source="test",
        content_type=ContentType.MARKDOWN,
        text="Long content",
        sections=[
            Section(
                id="s1",
                title="Large Section",
                content="This is content. " * 100,  # Very long
                level=1,
            ),
        ],
    )

    chunks = chunk_structure(doc, chunk_size=200)

    # Large section should be split
    assert len(chunks) > 1


# =============================================================================
# ID Generation Tests (10 points)
# =============================================================================


def test_id_deterministic() -> None:
    """Test chunk IDs are deterministic (10 points)."""
    from lab.chunker import generate_chunk_id

    id1 = generate_chunk_id("doc-1", 0)
    id2 = generate_chunk_id("doc-1", 0)
    id3 = generate_chunk_id("doc-1", 1)

    assert id1 == id2  # Same inputs = same output
    assert id1 != id3  # Different index = different ID


# =============================================================================
# Comparison Tests (15 points)
# =============================================================================


def test_compare_stats() -> None:
    """Test chunker comparison returns stats (15 points)."""
    from lab.chunker import compare_chunkers

    text = "This is a test document. " * 50

    stats = compare_chunkers(text, "doc-1", chunk_size=200)

    assert "fixed" in stats
    assert "recursive" in stats
    assert "semantic" in stats

    for strategy, data in stats.items():
        assert "num_chunks" in data
        assert "avg_size" in data
        assert data["num_chunks"] > 0
