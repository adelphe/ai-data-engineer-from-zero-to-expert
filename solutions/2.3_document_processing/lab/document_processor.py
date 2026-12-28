"""Solution for Lab 2.3: Document Processing.

This module implements a document processing pipeline that:
- Parses HTML and Markdown documents
- Computes MinHash signatures for similarity
- Detects near-duplicate documents
- Removes boilerplate content
"""

from dataclasses import dataclass, field

import numpy as np

from aide.parse import (
    BoilerplateRemover,
    ContentType,
    Document,
    HTMLParser,
    MarkdownParser,
    MinHasher,
    NearDuplicateDetector,
    ParsedDocument,
)


# =============================================================================
# Task 1: HTML Parsing
# =============================================================================


def parse_html_document(html_content: str, doc_id: str) -> ParsedDocument:
    """Parse HTML and extract sections, tables, and clean text.

    Args:
        html_content: Raw HTML string.
        doc_id: Unique document identifier.

    Returns:
        ParsedDocument with extracted structure.
    """
    # Create document wrapper
    doc = Document(
        id=doc_id,
        content=html_content,
        content_type=ContentType.HTML,
        source="html",
    )

    # Parse with HTMLParser
    parser = HTMLParser()
    return parser.parse(doc)


# =============================================================================
# Task 2: Markdown Parsing
# =============================================================================


def parse_markdown_document(md_content: str, doc_id: str) -> ParsedDocument:
    """Parse Markdown and extract sections, tables, and clean text.

    Args:
        md_content: Raw Markdown string.
        doc_id: Unique document identifier.

    Returns:
        ParsedDocument with extracted structure.
    """
    # Create document wrapper
    doc = Document(
        id=doc_id,
        content=md_content,
        content_type=ContentType.MARKDOWN,
        source="markdown",
    )

    # Parse with MarkdownParser
    parser = MarkdownParser()
    return parser.parse(doc)


# =============================================================================
# Task 3: MinHash Signatures
# =============================================================================

# Global hasher for consistency
_HASHER = MinHasher(num_hashes=128, ngram_size=3, seed=42)


def compute_minhash(text: str, num_hashes: int = 128) -> np.ndarray:
    """Compute MinHash signature for near-duplicate detection.

    Args:
        text: Document text.
        num_hashes: Number of hash functions (signature size).

    Returns:
        MinHash signature as numpy array of shape (num_hashes,).
    """
    global _HASHER

    # Create hasher with requested size if different
    if num_hashes != 128:
        hasher = MinHasher(num_hashes=num_hashes, ngram_size=3, seed=42)
        return hasher.compute(text)

    return _HASHER.compute(text)


def estimate_similarity(sig1: np.ndarray, sig2: np.ndarray) -> float:
    """Estimate Jaccard similarity from MinHash signatures.

    Args:
        sig1: First MinHash signature.
        sig2: Second MinHash signature.

    Returns:
        Estimated similarity (0.0 to 1.0).
    """
    return float(np.mean(sig1 == sig2))


# =============================================================================
# Task 4: Near-Duplicate Detection
# =============================================================================


@dataclass
class DuplicateGroup:
    """Group of near-duplicate documents."""

    canonical_id: str
    duplicate_ids: list[str] = field(default_factory=list)
    similarity: float = 0.0

    @property
    def all_ids(self) -> list[str]:
        return [self.canonical_id] + self.duplicate_ids


def find_near_duplicates(
    documents: list[tuple[str, str]],  # (id, text) pairs
    threshold: float = 0.8,
) -> list[DuplicateGroup]:
    """Find groups of near-duplicate documents.

    Args:
        documents: List of (doc_id, text) tuples.
        threshold: Minimum similarity to be considered a duplicate.

    Returns:
        List of DuplicateGroup objects.
    """
    # Create detector
    detector = NearDuplicateDetector(
        threshold=threshold,
        num_hashes=128,
        num_bands=16,
        ngram_size=3,
        seed=42,
    )

    # Add all documents
    for doc_id, text in documents:
        detector.add(doc_id, text)

    # Find duplicates
    aide_groups = detector.find_duplicates()

    # Convert to our DuplicateGroup format
    return [
        DuplicateGroup(
            canonical_id=g.canonical_id,
            duplicate_ids=g.duplicate_ids,
            similarity=g.similarity,
        )
        for g in aide_groups
    ]


# =============================================================================
# Task 5: Boilerplate Removal
# =============================================================================


def remove_boilerplate(
    text: str,
    patterns: list[str] | None = None,
) -> str:
    """Remove boilerplate content from text.

    Args:
        text: Document text.
        patterns: Optional custom patterns to remove.

    Returns:
        Text with boilerplate removed.
    """
    if not text:
        return ""

    # Create remover with default patterns
    remover = BoilerplateRemover(use_default_patterns=True)

    # Remove boilerplate
    result = remover.remove(text)

    return result.clean_text


# =============================================================================
# Task 6: Full Pipeline
# =============================================================================


@dataclass
class ProcessingResult:
    """Result of document collection processing."""

    total_processed: int = 0
    parsed_documents: list[ParsedDocument] = field(default_factory=list)
    duplicate_groups: int = 0
    total_sections: int = 0
    total_tables: int = 0
    avg_boilerplate_removed: float = 0.0


def process_document_collection(
    documents: list[Document],
) -> ProcessingResult:
    """Process a collection of documents end-to-end.

    Args:
        documents: List of Document objects to process.

    Returns:
        ProcessingResult with statistics.
    """
    result = ProcessingResult()
    parsed_docs: list[ParsedDocument] = []
    doc_texts: list[tuple[str, str]] = []
    total_original_length = 0
    total_clean_length = 0

    # Create parsers
    html_parser = HTMLParser()
    md_parser = MarkdownParser()
    boilerplate_remover = BoilerplateRemover()

    # Process each document
    for doc in documents:
        # Parse based on content type
        if doc.content_type == ContentType.HTML:
            parsed = html_parser.parse(doc)
        elif doc.content_type == ContentType.MARKDOWN:
            parsed = md_parser.parse(doc)
        else:
            # Plain text - create minimal parsed doc
            content = doc.content if isinstance(doc.content, str) else doc.content.decode()
            parsed = ParsedDocument(
                id=doc.id,
                title=doc.title or "",
                source=doc.source,
                content_type=doc.content_type,
                text=content,
            )

        # Remove boilerplate
        original_text = parsed.text
        total_original_length += len(original_text)

        clean_result = boilerplate_remover.remove(original_text)
        parsed.text = clean_result.clean_text
        total_clean_length += len(parsed.text)

        parsed_docs.append(parsed)
        doc_texts.append((parsed.id, parsed.text))

        # Count sections and tables
        result.total_sections += len(parsed.sections)
        result.total_tables += len(parsed.tables)

    # Find duplicates
    dup_groups = find_near_duplicates(doc_texts, threshold=0.8)

    # Compute statistics
    result.total_processed = len(documents)
    result.parsed_documents = parsed_docs
    result.duplicate_groups = len(dup_groups)

    if total_original_length > 0:
        result.avg_boilerplate_removed = 1.0 - (total_clean_length / total_original_length)

    return result


if __name__ == "__main__":
    from aide.parse import Document, ContentType

    print("Document Processing Pipeline - Solution")
    print("=" * 40)

    # Example documents
    docs = [
        Document(
            id="html-1",
            content="""
            <html>
            <head><title>Return Policy</title></head>
            <body>
                <nav>Home | Products | Contact</nav>
                <h1>Return Policy</h1>
                <p>You may return items within 30 days.</p>
                <footer>Copyright © 2024 NorthPeak</footer>
            </body>
            </html>
            """,
            content_type=ContentType.HTML,
            source="wiki",
        ),
        Document(
            id="md-1",
            content="""
# Shipping Information

We offer free shipping on orders over $50.

| Region | Time |
|--------|------|
| US     | 3-5 days |
| Canada | 5-7 days |
            """,
            content_type=ContentType.MARKDOWN,
            source="wiki",
        ),
    ]

    result = process_document_collection(docs)

    print(f"Processed: {result.total_processed} documents")
    print(f"Sections: {result.total_sections}")
    print(f"Tables: {result.total_tables}")
    print(f"Duplicate groups: {result.duplicate_groups}")
    print(f"Boilerplate removed: {result.avg_boilerplate_removed:.1%}")
