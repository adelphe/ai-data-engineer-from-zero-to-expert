"""Base classes for document parsing.

This module defines the common interface for document parsers and
the data structures for parsed documents.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any, Protocol


class ContentType(StrEnum):
    """Supported content types."""

    HTML = "text/html"
    MARKDOWN = "text/markdown"
    PLAIN_TEXT = "text/plain"
    PDF = "application/pdf"
    DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


@dataclass
class Section:
    """A structural section of a document.

    Sections represent logical divisions like chapters, headings, or
    paragraphs with their hierarchical level.
    """

    id: str
    title: str
    content: str
    level: int  # 1 = top-level heading, 2 = subheading, etc.
    parent_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def content_hash(self) -> str:
        """Compute content hash for change detection."""
        return hashlib.sha256(self.content.encode()).hexdigest()[:16]


@dataclass
class Table:
    """A table extracted from a document.

    Tables are represented as a list of rows, where each row is a list
    of cell values.
    """

    id: str
    headers: list[str]
    rows: list[list[str]]
    caption: str | None = None
    section_id: str | None = None  # Parent section

    @property
    def num_rows(self) -> int:
        return len(self.rows)

    @property
    def num_cols(self) -> int:
        return len(self.headers) if self.headers else 0

    def to_markdown(self) -> str:
        """Convert table to markdown format."""
        if not self.headers:
            return ""

        lines = []
        # Headers
        lines.append("| " + " | ".join(self.headers) + " |")
        lines.append("| " + " | ".join(["---"] * len(self.headers)) + " |")
        # Rows
        for row in self.rows:
            # Pad row if needed
            padded_row = row + [""] * (len(self.headers) - len(row))
            lines.append("| " + " | ".join(padded_row[: len(self.headers)]) + " |")

        return "\n".join(lines)


@dataclass
class Document:
    """A raw document to be parsed.

    This represents the input to a parser - the raw content along with
    metadata about where it came from.
    """

    id: str
    content: str | bytes
    content_type: ContentType
    source: str  # e.g., "wiki", "drive", "tickets"
    path: str | None = None  # Original file path or URL
    title: str | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def content_hash(self) -> str:
        """Compute content hash for deduplication."""
        if isinstance(self.content, bytes):
            return hashlib.sha256(self.content).hexdigest()
        return hashlib.sha256(self.content.encode()).hexdigest()


@dataclass
class ParsedDocument:
    """A parsed document with extracted structure.

    This is the output of a parser - the document broken down into
    sections, tables, and clean text suitable for chunking.
    """

    id: str
    title: str
    source: str
    content_type: ContentType
    text: str  # Full extracted text
    sections: list[Section] = field(default_factory=list)
    tables: list[Table] = field(default_factory=list)
    links: list[tuple[str, str]] = field(default_factory=list)  # (text, url)
    metadata: dict[str, Any] = field(default_factory=dict)
    parse_warnings: list[str] = field(default_factory=list)

    @property
    def content_hash(self) -> str:
        """Compute content hash for change detection."""
        return hashlib.sha256(self.text.encode()).hexdigest()

    @property
    def word_count(self) -> int:
        """Count words in the document."""
        return len(self.text.split())

    def get_section(self, section_id: str) -> Section | None:
        """Get a section by ID."""
        for section in self.sections:
            if section.id == section_id:
                return section
        return None

    def get_headings(self, max_level: int = 3) -> list[str]:
        """Get all headings up to a certain level."""
        return [s.title for s in self.sections if s.level <= max_level]


class DocumentParser(Protocol):
    """Protocol for document parsers.

    All parsers must implement this protocol to work with the pipeline.
    """

    def parse(self, document: Document) -> ParsedDocument:
        """Parse a document and extract structure.

        Args:
            document: The raw document to parse.

        Returns:
            ParsedDocument with extracted sections and tables.
        """
        ...

    def can_parse(self, content_type: ContentType) -> bool:
        """Check if this parser can handle the given content type.

        Args:
            content_type: The content type to check.

        Returns:
            True if this parser can handle the content type.
        """
        ...
