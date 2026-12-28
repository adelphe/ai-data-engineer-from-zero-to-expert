"""Markdown document parser.

Parses Markdown documents, extracting structure (headings, sections),
code blocks, links, and clean text content.

Introduced in Module 2.3 (Document Processing).
"""

from __future__ import annotations

import re
from typing import Any

from aide.parse.base import (
    ContentType,
    Document,
    ParsedDocument,
    Section,
    Table,
)


class MarkdownParser:
    """Parser for Markdown documents.

    Extracts structure, tables, links, and clean text from Markdown.
    Uses regex-based parsing for simplicity and no external dependencies.

    Example:
        >>> parser = MarkdownParser()
        >>> doc = Document(
        ...     id="doc-1",
        ...     content="# Title\\n\\nSome content",
        ...     content_type=ContentType.MARKDOWN,
        ...     source="wiki",
        ... )
        >>> parsed = parser.parse(doc)
        >>> parsed.title
        'Title'
        >>> len(parsed.sections)
        1
    """

    # Patterns
    HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.+)$", re.MULTILINE)
    LINK_PATTERN = re.compile(r"\[([^\]]+)\]\(([^)]+)\)")
    TABLE_PATTERN = re.compile(
        r"^\|(.+)\|\s*\n\|[\s\-:|]+\|\s*\n((?:\|.+\|\s*\n?)+)",
        re.MULTILINE,
    )
    CODE_BLOCK_PATTERN = re.compile(r"```[\w]*\n(.*?)```", re.DOTALL)
    INLINE_CODE_PATTERN = re.compile(r"`([^`]+)`")

    def __init__(
        self,
        extract_tables: bool = True,
        extract_links: bool = True,
        preserve_code_blocks: bool = True,
    ) -> None:
        """Initialize the Markdown parser.

        Args:
            extract_tables: Whether to extract tables.
            extract_links: Whether to extract links.
            preserve_code_blocks: Whether to include code block content.
        """
        self.extract_tables = extract_tables
        self.extract_links = extract_links
        self.preserve_code_blocks = preserve_code_blocks

    def can_parse(self, content_type: ContentType) -> bool:
        """Check if this parser can handle Markdown."""
        return content_type == ContentType.MARKDOWN

    def _extract_headings(self, content: str) -> list[tuple[int, str, str]]:
        """Extract headings from Markdown.

        Returns:
            List of (level, id, text) tuples.
        """
        headings = []
        id_counter = 0

        for match in self.HEADING_PATTERN.finditer(content):
            level = len(match.group(1))
            text = match.group(2).strip()
            # Generate slug-like ID
            id_counter += 1
            heading_id = f"heading-{id_counter}"
            headings.append((level, heading_id, text))

        return headings

    def _extract_links(self, content: str) -> list[tuple[str, str]]:
        """Extract links from Markdown.

        Returns:
            List of (text, url) tuples.
        """
        links = []
        for match in self.LINK_PATTERN.finditer(content):
            text = match.group(1).strip()
            url = match.group(2).strip()
            if text and url:
                links.append((text, url))
        return links

    def _extract_tables(self, content: str) -> list[Table]:
        """Extract tables from Markdown.

        Returns:
            List of Table objects.
        """
        tables = []
        table_counter = 0

        for match in self.TABLE_PATTERN.finditer(content):
            table_counter += 1
            header_line = match.group(1)
            body_lines = match.group(2).strip()

            # Parse headers
            headers = [cell.strip() for cell in header_line.split("|") if cell.strip()]

            # Parse rows
            rows = []
            for line in body_lines.split("\n"):
                line = line.strip()
                if line and "|" in line:
                    cells = [cell.strip() for cell in line.split("|") if cell.strip()]
                    if cells:
                        rows.append(cells)

            if headers:
                tables.append(
                    Table(
                        id=f"table-{table_counter}",
                        headers=headers,
                        rows=rows,
                    )
                )

        return tables

    def _clean_text(self, content: str) -> str:
        """Clean Markdown to plain text.

        Removes formatting syntax while preserving content.
        """
        text = content

        # Remove code blocks but optionally keep content
        if not self.preserve_code_blocks:
            text = self.CODE_BLOCK_PATTERN.sub("", text)
        else:
            text = self.CODE_BLOCK_PATTERN.sub(r"\1", text)

        # Remove inline code backticks
        text = self.INLINE_CODE_PATTERN.sub(r"\1", text)

        # Convert links to just text
        text = self.LINK_PATTERN.sub(r"\1", text)

        # Remove image syntax
        text = re.sub(r"!\[([^\]]*)\]\([^)]+\)", r"\1", text)

        # Remove bold/italic markers
        text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
        text = re.sub(r"\*([^*]+)\*", r"\1", text)
        text = re.sub(r"__([^_]+)__", r"\1", text)
        text = re.sub(r"_([^_]+)_", r"\1", text)

        # Remove heading markers (but keep text)
        text = re.sub(r"^#{1,6}\s+", "", text, flags=re.MULTILINE)

        # Remove table formatting
        text = re.sub(r"^\|[\s\-:|]+\|$", "", text, flags=re.MULTILINE)

        # Remove blockquote markers
        text = re.sub(r"^>\s+", "", text, flags=re.MULTILINE)

        # Remove list markers
        text = re.sub(r"^[\s]*[-*+]\s+", "", text, flags=re.MULTILINE)
        text = re.sub(r"^[\s]*\d+\.\s+", "", text, flags=re.MULTILINE)

        # Remove horizontal rules
        text = re.sub(r"^[-*_]{3,}$", "", text, flags=re.MULTILINE)

        # Normalize whitespace
        text = re.sub(r"\n{3,}", "\n\n", text)
        text = re.sub(r" +", " ", text)

        return text.strip()

    def parse(self, document: Document) -> ParsedDocument:
        """Parse a Markdown document.

        Args:
            document: The Markdown document to parse.

        Returns:
            ParsedDocument with extracted structure.
        """
        # Get content as string
        if isinstance(document.content, bytes):
            content = document.content.decode("utf-8", errors="replace")
        else:
            content = document.content

        warnings: list[str] = []

        # Extract headings
        headings = self._extract_headings(content)

        # Build sections
        sections: list[Section] = []
        parent_stack: list[str] = []

        for level, heading_id, heading_text in headings:
            # Find parent
            while len(parent_stack) >= level:
                parent_stack.pop()

            parent_id = parent_stack[-1] if parent_stack else None

            section = Section(
                id=heading_id,
                title=heading_text,
                content="",
                level=level,
                parent_id=parent_id,
            )
            sections.append(section)
            parent_stack.append(heading_id)

        # Extract tables
        tables: list[Table] = []
        if self.extract_tables:
            tables = self._extract_tables(content)

        # Extract links
        links: list[tuple[str, str]] = []
        if self.extract_links:
            links = self._extract_links(content)

        # Clean text
        text = self._clean_text(content)

        # Determine title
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
            links=links,
            metadata=document.metadata,
            parse_warnings=warnings,
        )
