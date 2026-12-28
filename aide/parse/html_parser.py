"""HTML document parser.

Parses HTML documents, extracting structure (headings, sections),
tables, links, and clean text content. Handles malformed HTML
gracefully and removes boilerplate elements.

Introduced in Module 2.3 (Document Processing).
"""

from __future__ import annotations

import re
from html.parser import HTMLParser as BaseHTMLParser
from typing import Any

from aide.parse.base import (
    ContentType,
    Document,
    ParsedDocument,
    Section,
    Table,
)


class HTMLTextExtractor(BaseHTMLParser):
    """Extract text and structure from HTML using the built-in parser.

    This parser extracts:
    - Clean text content
    - Headings (h1-h6)
    - Links
    - Tables
    """

    def __init__(self) -> None:
        super().__init__()
        self.text_parts: list[str] = []
        self.headings: list[tuple[int, str, str]] = []  # (level, id, text)
        self.links: list[tuple[str, str]] = []  # (text, url)
        self.tables: list[dict[str, Any]] = []

        # State tracking
        self._current_tag: str | None = None
        self._current_heading_level: int = 0
        self._current_heading_text: str = ""
        self._current_heading_id: str = ""
        self._current_link_href: str = ""
        self._current_link_text: str = ""
        self._in_table = False
        self._current_table: dict[str, Any] = {}
        self._current_row: list[str] = []
        self._current_cell: str = ""
        self._skip_content = False
        self._id_counter = 0

    def _generate_id(self, prefix: str = "section") -> str:
        """Generate a unique ID."""
        self._id_counter += 1
        return f"{prefix}-{self._id_counter}"

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._current_tag = tag
        attrs_dict = dict(attrs)

        # Skip script, style, nav, footer, header content
        if tag in ("script", "style", "nav", "footer", "header", "aside"):
            self._skip_content = True
            return

        # Headings
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._current_heading_level = int(tag[1])
            self._current_heading_text = ""
            self._current_heading_id = attrs_dict.get("id", "")

        # Links
        elif tag == "a":
            self._current_link_href = attrs_dict.get("href", "")
            self._current_link_text = ""

        # Tables
        elif tag == "table":
            self._in_table = True
            self._current_table = {
                "id": attrs_dict.get("id", self._generate_id("table")),
                "caption": None,
                "headers": [],
                "rows": [],
            }

        elif tag == "caption" and self._in_table:
            pass  # Text will be captured

        elif tag == "tr" and self._in_table:
            self._current_row = []

        elif tag in ("th", "td") and self._in_table:
            self._current_cell = ""

        # Block elements add line breaks
        elif tag in ("p", "div", "br", "li", "dt", "dd"):
            self.text_parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        # Re-enable content after skipped sections
        if tag in ("script", "style", "nav", "footer", "header", "aside"):
            self._skip_content = False
            return

        if self._skip_content:
            return

        # Headings
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            heading_id = self._current_heading_id or self._generate_id("heading")
            if self._current_heading_text.strip():
                self.headings.append(
                    (self._current_heading_level, heading_id, self._current_heading_text.strip())
                )
                self.text_parts.append(f"\n\n{self._current_heading_text.strip()}\n\n")
            self._current_heading_level = 0
            self._current_heading_text = ""

        # Links
        elif tag == "a":
            if self._current_link_href and self._current_link_text.strip():
                self.links.append(
                    (self._current_link_text.strip(), self._current_link_href)
                )
            self._current_link_href = ""

        # Tables
        elif tag == "table":
            if self._current_table:
                self.tables.append(self._current_table)
            self._in_table = False
            self._current_table = {}

        elif tag in ("th", "td") and self._in_table:
            self._current_row.append(self._current_cell.strip())
            self._current_cell = ""

        elif tag == "tr" and self._in_table:
            if self._current_row:
                # First row with th tags goes to headers
                if not self._current_table.get("headers") and self._current_tag == "th":
                    self._current_table["headers"] = self._current_row
                else:
                    # If no headers yet and this is a data row, use first row as headers
                    if not self._current_table.get("headers"):
                        self._current_table["headers"] = self._current_row
                    else:
                        self._current_table["rows"].append(self._current_row)
            self._current_row = []

        # Block elements add line breaks
        elif tag in ("p", "div", "li", "dt", "dd"):
            self.text_parts.append("\n")

        self._current_tag = None

    def handle_data(self, data: str) -> None:
        if self._skip_content:
            return

        text = data.strip()
        if not text:
            return

        # Capture heading text
        if self._current_heading_level > 0:
            self._current_heading_text += data

        # Capture link text
        if self._current_link_href:
            self._current_link_text += data

        # Capture table cell text
        if self._in_table and self._current_tag in ("th", "td"):
            self._current_cell += data

        # Capture caption
        if self._in_table and self._current_tag == "caption":
            self._current_table["caption"] = text

        # Regular text (not in heading/link/table)
        if (
            self._current_heading_level == 0
            and not self._current_link_href
            and not self._in_table
        ):
            self.text_parts.append(data)

    def get_text(self) -> str:
        """Get the extracted text, cleaned up."""
        text = " ".join(self.text_parts)
        # Normalize whitespace
        text = re.sub(r"\s+", " ", text)
        text = re.sub(r"\n\s*\n", "\n\n", text)
        return text.strip()


class HTMLParser:
    """Parser for HTML documents.

    Extracts structure, tables, links, and clean text from HTML.
    Handles malformed HTML gracefully using Python's built-in parser.

    Example:
        >>> parser = HTMLParser()
        >>> doc = Document(
        ...     id="doc-1",
        ...     content="<h1>Title</h1><p>Content</p>",
        ...     content_type=ContentType.HTML,
        ...     source="wiki",
        ... )
        >>> parsed = parser.parse(doc)
        >>> parsed.title
        'Title'
        >>> len(parsed.sections)
        1
    """

    def __init__(
        self,
        extract_tables: bool = True,
        extract_links: bool = True,
        min_section_length: int = 10,
    ) -> None:
        """Initialize the HTML parser.

        Args:
            extract_tables: Whether to extract tables.
            extract_links: Whether to extract links.
            min_section_length: Minimum characters for a section to be included.
        """
        self.extract_tables = extract_tables
        self.extract_links = extract_links
        self.min_section_length = min_section_length

    def can_parse(self, content_type: ContentType) -> bool:
        """Check if this parser can handle HTML."""
        return content_type == ContentType.HTML

    def parse(self, document: Document) -> ParsedDocument:
        """Parse an HTML document.

        Args:
            document: The HTML document to parse.

        Returns:
            ParsedDocument with extracted structure.
        """
        # Get content as string
        if isinstance(document.content, bytes):
            content = document.content.decode("utf-8", errors="replace")
        else:
            content = document.content

        # Parse HTML
        extractor = HTMLTextExtractor()
        try:
            extractor.feed(content)
        except Exception as e:
            # Return partial results on error
            return ParsedDocument(
                id=document.id,
                title=document.title or "",
                source=document.source,
                content_type=document.content_type,
                text=content,
                parse_warnings=[f"HTML parsing error: {e}"],
            )

        # Extract text
        text = extractor.get_text()

        # Build sections from headings
        sections: list[Section] = []
        parent_stack: list[str] = []  # Stack of parent IDs by level

        for level, heading_id, heading_text in extractor.headings:
            # Find parent (most recent heading with lower level)
            while len(parent_stack) >= level:
                parent_stack.pop()

            parent_id = parent_stack[-1] if parent_stack else None

            section = Section(
                id=heading_id,
                title=heading_text,
                content="",  # Content filled later if needed
                level=level,
                parent_id=parent_id,
            )
            sections.append(section)
            parent_stack.append(heading_id)

        # Build tables
        tables: list[Table] = []
        if self.extract_tables:
            for t in extractor.tables:
                if t.get("headers"):
                    tables.append(
                        Table(
                            id=t["id"],
                            headers=t["headers"],
                            rows=t["rows"],
                            caption=t.get("caption"),
                        )
                    )

        # Extract title
        title = document.title
        if not title and sections:
            # Use first h1 as title
            for s in sections:
                if s.level == 1:
                    title = s.title
                    break

        return ParsedDocument(
            id=document.id,
            title=title or "",
            source=document.source,
            content_type=document.content_type,
            text=text,
            sections=sections,
            tables=tables,
            links=extractor.links if self.extract_links else [],
            metadata=document.metadata,
        )
