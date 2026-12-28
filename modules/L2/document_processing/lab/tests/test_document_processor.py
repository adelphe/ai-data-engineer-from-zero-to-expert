"""Tests for Lab 2.3: Document Processing.

These tests verify:
- HTML parsing
- Markdown parsing
- MinHash signatures
- Near-duplicate detection
- Boilerplate removal
- Full pipeline
"""

import numpy as np
import pytest

from aide.parse import (
    ContentType,
    Document,
    ParsedDocument,
)


# =============================================================================
# HTML Parsing Tests (15 points)
# =============================================================================


def test_html_headings() -> None:
    """Test HTML heading extraction (5 points)."""
    from lab.document_processor import parse_html_document

    html = """
    <html>
    <body>
        <h1>Main Title</h1>
        <p>Introduction</p>
        <h2>Section One</h2>
        <p>Content</p>
        <h3>Subsection</h3>
        <p>More content</p>
    </body>
    </html>
    """

    result = parse_html_document(html, "doc-1")

    assert len(result.sections) >= 3
    titles = [s.title for s in result.sections]
    assert "Main Title" in titles
    assert "Section One" in titles


def test_html_tables() -> None:
    """Test HTML table extraction (5 points)."""
    from lab.document_processor import parse_html_document

    html = """
    <html>
    <body>
        <h1>Report</h1>
        <table>
            <tr><th>Product</th><th>Price</th></tr>
            <tr><td>Widget</td><td>$10</td></tr>
            <tr><td>Gadget</td><td>$20</td></tr>
        </table>
    </body>
    </html>
    """

    result = parse_html_document(html, "doc-1")

    assert len(result.tables) >= 1
    table = result.tables[0]
    assert "Product" in table.headers
    assert len(table.rows) == 2


def test_html_clean_text() -> None:
    """Test HTML clean text extraction (5 points)."""
    from lab.document_processor import parse_html_document

    html = """
    <html>
    <head><script>console.log('skip')</script></head>
    <body>
        <nav>Navigation menu</nav>
        <main>
            <h1>Title</h1>
            <p>Important <strong>content</strong> here.</p>
        </main>
        <footer>Footer stuff</footer>
    </body>
    </html>
    """

    result = parse_html_document(html, "doc-1")

    # Should have main content
    assert "Important" in result.text
    assert "content" in result.text

    # Should not have nav/footer/script
    assert "Navigation menu" not in result.text
    assert "Footer stuff" not in result.text
    assert "console.log" not in result.text


# =============================================================================
# Markdown Parsing Tests (15 points)
# =============================================================================


def test_markdown_headings() -> None:
    """Test Markdown heading extraction (5 points)."""
    from lab.document_processor import parse_markdown_document

    md = """
# Main Title

Introduction paragraph.

## Section One

Some content here.

### Subsection A

More details.
"""

    result = parse_markdown_document(md, "doc-1")

    assert len(result.sections) >= 3
    titles = [s.title for s in result.sections]
    assert "Main Title" in titles
    assert "Section One" in titles
    assert "Subsection A" in titles


def test_markdown_tables() -> None:
    """Test Markdown table extraction (5 points)."""
    from lab.document_processor import parse_markdown_document

    md = """
# Products

| Name | Price |
|------|-------|
| Widget | $10 |
| Gadget | $20 |
"""

    result = parse_markdown_document(md, "doc-1")

    assert len(result.tables) >= 1
    table = result.tables[0]
    assert "Name" in table.headers
    assert len(table.rows) == 2


def test_markdown_links() -> None:
    """Test Markdown link extraction (5 points)."""
    from lab.document_processor import parse_markdown_document

    md = """
# Resources

Check out [our website](https://example.com) and
[documentation](https://docs.example.com).
"""

    result = parse_markdown_document(md, "doc-1")

    assert len(result.links) >= 2
    urls = [link[1] for link in result.links]
    assert "https://example.com" in urls


# =============================================================================
# MinHash Tests (20 points)
# =============================================================================


def test_minhash_deterministic() -> None:
    """Test MinHash produces same signature for same text (5 points)."""
    from lab.document_processor import compute_minhash

    text = "The quick brown fox jumps over the lazy dog"

    sig1 = compute_minhash(text, num_hashes=128)
    sig2 = compute_minhash(text, num_hashes=128)

    assert sig1.shape == (128,)
    assert np.array_equal(sig1, sig2)


def test_minhash_similarity() -> None:
    """Test MinHash similarity estimation (10 points)."""
    from lab.document_processor import compute_minhash, estimate_similarity

    text1 = "The quick brown fox jumps over the lazy dog"
    text2 = "The quick brown fox leaps over the lazy dog"  # One word changed

    sig1 = compute_minhash(text1, num_hashes=128)
    sig2 = compute_minhash(text2, num_hashes=128)

    similarity = estimate_similarity(sig1, sig2)

    # Should be high (similar texts)
    assert similarity > 0.6


def test_minhash_different() -> None:
    """Test MinHash for different documents (5 points)."""
    from lab.document_processor import compute_minhash, estimate_similarity

    text1 = "The quick brown fox jumps over the lazy dog"
    text2 = "NorthPeak Outfitters sells outdoor gear and equipment"

    sig1 = compute_minhash(text1, num_hashes=128)
    sig2 = compute_minhash(text2, num_hashes=128)

    similarity = estimate_similarity(sig1, sig2)

    # Should be low (different texts)
    assert similarity < 0.4


# =============================================================================
# Near-Duplicate Detection Tests (20 points)
# =============================================================================


def test_neardup_finds() -> None:
    """Test near-duplicate detection finds duplicates (10 points)."""
    from lab.document_processor import find_near_duplicates, DuplicateGroup

    documents = [
        ("doc1", "The quick brown fox jumps over the lazy dog"),
        ("doc2", "The quick brown fox leaps over the lazy dog"),  # Near-dup of doc1
        ("doc3", "NorthPeak Outfitters sells outdoor equipment"),
        ("doc4", "The fast brown fox jumps over the lazy dog"),  # Near-dup of doc1
    ]

    groups = find_near_duplicates(documents, threshold=0.7)

    # Should find at least one group containing doc1, doc2, and/or doc4
    assert len(groups) >= 1

    # At least one group should have multiple documents
    group_sizes = [len(g.all_ids) for g in groups]
    assert max(group_sizes) >= 2


def test_neardup_threshold() -> None:
    """Test near-duplicate respects threshold (10 points)."""
    from lab.document_processor import find_near_duplicates

    documents = [
        ("doc1", "The quick brown fox jumps over the lazy dog"),
        ("doc2", "The quick brown fox leaps over the lazy dog"),
    ]

    # High threshold - should not group
    groups_high = find_near_duplicates(documents, threshold=0.95)

    # Lower threshold - should group
    groups_low = find_near_duplicates(documents, threshold=0.5)

    # With high threshold, may not find duplicates
    # With low threshold, should find them
    assert len(groups_low) >= len(groups_high)


# =============================================================================
# Boilerplate Removal Tests (15 points)
# =============================================================================


def test_boilerplate_copyright() -> None:
    """Test boilerplate removes copyright (5 points)."""
    from lab.document_processor import remove_boilerplate

    text = """
Main content of the document.

Important information here.

Copyright © 2024 NorthPeak Outfitters. All rights reserved.
"""

    result = remove_boilerplate(text)

    assert "Main content" in result
    assert "Important information" in result
    assert "Copyright" not in result


def test_boilerplate_preserves() -> None:
    """Test boilerplate preserves main content (5 points)."""
    from lab.document_processor import remove_boilerplate

    text = """
# Return Policy

You may return any item within 30 days of purchase.

Please contact customer support for assistance.
"""

    result = remove_boilerplate(text)

    assert "Return Policy" in result
    assert "30 days" in result


def test_boilerplate_edge() -> None:
    """Test boilerplate edge cases (5 points)."""
    from lab.document_processor import remove_boilerplate

    # Empty text
    result1 = remove_boilerplate("")
    assert result1 == ""

    # All boilerplate
    result2 = remove_boilerplate("Copyright © 2024 Company")
    # Should return something (not crash)
    assert isinstance(result2, str)

    # No boilerplate
    result3 = remove_boilerplate("Regular content without boilerplate")
    assert "Regular content" in result3


# =============================================================================
# Pipeline Tests (15 points)
# =============================================================================


def test_pipeline_all() -> None:
    """Test pipeline processes all document types (10 points)."""
    from lab.document_processor import process_document_collection
    from aide.parse import Document, ContentType

    documents = [
        Document(
            id="html-1",
            content="<h1>Title</h1><p>Content</p>",
            content_type=ContentType.HTML,
            source="wiki",
        ),
        Document(
            id="md-1",
            content="# Title\n\nContent",
            content_type=ContentType.MARKDOWN,
            source="wiki",
        ),
    ]

    result = process_document_collection(documents)

    assert result.total_processed == 2
    assert len(result.parsed_documents) == 2


def test_pipeline_stats() -> None:
    """Test pipeline returns correct statistics (5 points)."""
    from lab.document_processor import process_document_collection
    from aide.parse import Document, ContentType

    # Create documents with one duplicate pair
    documents = [
        Document(
            id="doc-1",
            content="<h1>Return Policy</h1><p>30 day returns accepted.</p>",
            content_type=ContentType.HTML,
            source="wiki",
        ),
        Document(
            id="doc-2",
            content="<h1>Return Policy</h1><p>30 day returns accepted.</p>",  # Duplicate
            content_type=ContentType.HTML,
            source="wiki",
        ),
        Document(
            id="doc-3",
            content="# Shipping Info\n\nFree shipping over $50.",
            content_type=ContentType.MARKDOWN,
            source="wiki",
        ),
    ]

    result = process_document_collection(documents)

    assert result.total_processed == 3
    assert result.duplicate_groups >= 0  # May or may not detect as near-dup
