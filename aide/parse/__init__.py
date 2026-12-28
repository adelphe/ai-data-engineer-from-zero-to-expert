"""Document parsing and processing for the AI Data Engineer course.

This module provides tools for:
- Parsing HTML, Markdown, PDF, DOCX documents
- Structure extraction (headings, sections, tables)
- Near-duplicate detection with MinHash/LSH
- Boilerplate removal

Introduced in Module 2.3 (Document Processing).
"""

from aide.parse.base import (
    ContentType,
    Document,
    DocumentParser,
    ParsedDocument,
    Section,
    Table,
)
from aide.parse.html_parser import HTMLParser
from aide.parse.markdown_parser import MarkdownParser
from aide.parse.dedup import (
    MinHasher,
    NearDuplicateDetector,
    DuplicateGroup,
)
from aide.parse.boilerplate import BoilerplateRemover

__all__ = [
    # Base classes
    "ContentType",
    "Document",
    "DocumentParser",
    "ParsedDocument",
    "Section",
    "Table",
    # Parsers
    "HTMLParser",
    "MarkdownParser",
    # Deduplication
    "MinHasher",
    "NearDuplicateDetector",
    "DuplicateGroup",
    # Boilerplate
    "BoilerplateRemover",
]
