"""Robust file reader with encoding fallback and error handling.

Production data files often have encoding issues, corrupt lines, and
unexpected formats. This module provides tools to read them safely.

Example:
    >>> from aide.io import RobustReader
    >>> reader = RobustReader(encoding_fallbacks=["utf-8", "latin-1", "cp1252"])
    >>> for line_num, content, warnings in reader.read_lines(Path("suppliers.csv")):
    ...     if warnings:
    ...         print(f"Line {line_num}: {warnings}")
    ...     process(content)
"""

import logging
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

logger = logging.getLogger(__name__)

# Common encodings to try, in order of preference
DEFAULT_ENCODING_FALLBACKS = [
    "utf-8",
    "utf-8-sig",  # UTF-8 with BOM
    "latin-1",  # ISO-8859-1, common in Western Europe
    "cp1252",  # Windows-1252, common in Windows files
    "iso-8859-15",  # Latin-9, Euro sign support
]


@dataclass
class LineResult:
    """Result of reading a single line.

    Attributes:
        line_num: 1-based line number in the file.
        content: The line content (may be empty string if line was skipped).
        warnings: List of warnings encountered while reading this line.
        skipped: Whether this line was skipped due to unrecoverable errors.
    """

    line_num: int
    content: str
    warnings: list[str] = field(default_factory=list)
    skipped: bool = False


class RobustReader:
    """Read files with encoding fallback and graceful error handling.

    This reader tries multiple encodings when opening a file, and can
    handle individual bad lines without failing the entire read.

    The fail-closed principle: when we can't reliably read data, we
    report it rather than silently dropping or corrupting it. Each
    problematic line yields warnings that the caller can inspect.

    Attributes:
        encoding_fallbacks: Ordered list of encodings to try.
        skip_blank_lines: Whether to skip empty/whitespace-only lines.
        max_line_length: Maximum line length before truncation warning.

    Example:
        >>> reader = RobustReader()
        >>> for line_num, content, warnings in reader.read_lines(path):
        ...     if warnings:
        ...         logger.warning(f"Line {line_num}: {warnings}")
        ...     yield content
    """

    def __init__(
        self,
        encoding_fallbacks: list[str] | None = None,
        skip_blank_lines: bool = False,
        max_line_length: int = 100_000,
    ) -> None:
        """Initialize the robust reader.

        Args:
            encoding_fallbacks: Encodings to try, in order. Defaults to
                common encodings (UTF-8, Latin-1, CP1252, etc.).
            skip_blank_lines: If True, skip lines that are empty or
                contain only whitespace.
            max_line_length: Lines longer than this trigger a truncation
                warning (but are still returned in full).
        """
        self.encoding_fallbacks = encoding_fallbacks or DEFAULT_ENCODING_FALLBACKS
        self.skip_blank_lines = skip_blank_lines
        self.max_line_length = max_line_length

    def detect_encoding(self, path: Path) -> tuple[str, list[str]]:
        """Detect the best encoding for a file.

        Tries each encoding in the fallback list and returns the first
        one that successfully reads the entire file without errors.

        Args:
            path: Path to the file to analyze.

        Returns:
            Tuple of (encoding_name, warnings). Warnings may include notes
            about encodings that were tried and failed.

        Raises:
            UnicodeDecodeError: If no encoding in the fallback list works.
        """
        warnings: list[str] = []

        for encoding in self.encoding_fallbacks:
            try:
                with open(path, encoding=encoding, errors="strict") as f:
                    # Read entire file to verify encoding works
                    f.read()
                    return encoding, warnings
            except UnicodeDecodeError:
                warnings.append(f"Encoding {encoding} failed")
                continue

        # If we get here, no encoding worked
        # Try again with the first encoding using replacement characters
        warnings.append(
            f"No encoding worked cleanly; using {self.encoding_fallbacks[0]} "
            "with replacement characters"
        )
        return self.encoding_fallbacks[0], warnings

    def read_lines(
        self, path: Path
    ) -> Iterator[tuple[int, str, list[str]]]:
        """Read lines from a file with robust error handling.

        Yields tuples of (line_number, content, warnings) for each line.
        Line numbers are 1-based. Warnings indicate any issues encountered
        while reading that specific line.

        Args:
            path: Path to the file to read.

        Yields:
            Tuples of (line_num, content, warnings) for each line.

        Example:
            >>> reader = RobustReader()
            >>> for line_num, content, warnings in reader.read_lines(path):
            ...     print(f"{line_num}: {content[:50]}")
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        # Detect encoding
        encoding, detect_warnings = self.detect_encoding(path)
        if detect_warnings:
            logger.info(f"Encoding detection for {path}: {detect_warnings}")

        # Read file with detected encoding
        with open(path, encoding=encoding, errors="replace") as f:
            for line_num, raw_line in enumerate(f, start=1):
                line_warnings: list[str] = []

                # Strip trailing newline/whitespace
                content = raw_line.rstrip("\n\r")

                # Check for replacement characters (indicates encoding issues)
                if "\ufffd" in content:
                    line_warnings.append(
                        "Line contains replacement characters (encoding issue)"
                    )

                # Check for null bytes or control characters
                if "\x00" in content:
                    line_warnings.append("Line contains null bytes")
                    content = content.replace("\x00", "")

                # Check for other problematic control characters (except tab)
                control_chars = [c for c in content if ord(c) < 32 and c not in "\t"]
                if control_chars:
                    line_warnings.append(
                        f"Line contains {len(control_chars)} control character(s)"
                    )
                    # Remove control characters for clean processing
                    content = "".join(
                        c for c in content if ord(c) >= 32 or c == "\t"
                    )

                # Check line length
                if len(content) > self.max_line_length:
                    line_warnings.append(
                        f"Line exceeds max length ({len(content)} > {self.max_line_length})"
                    )

                # Skip blank lines if configured
                if self.skip_blank_lines and not content.strip():
                    continue

                yield line_num, content, line_warnings

    def read_all(self, path: Path) -> tuple[list[str], list[tuple[int, list[str]]]]:
        """Read all lines and return content plus warnings summary.

        Convenience method for cases where you want all lines at once
        and a summary of any issues.

        Args:
            path: Path to the file to read.

        Returns:
            Tuple of (lines, warnings_by_line). warnings_by_line is a list
            of (line_num, warnings) tuples for lines that had warnings.
        """
        lines: list[str] = []
        warnings_by_line: list[tuple[int, list[str]]] = []

        for line_num, content, warnings in self.read_lines(path):
            lines.append(content)
            if warnings:
                warnings_by_line.append((line_num, warnings))

        return lines, warnings_by_line

    def count_issues(self, path: Path) -> dict[str, int]:
        """Count issues found while reading a file.

        Useful for quality reports and monitoring.

        Args:
            path: Path to the file to analyze.

        Returns:
            Dictionary mapping issue type to count.
        """
        issue_counts: dict[str, int] = {}

        for _, _, warnings in self.read_lines(path):
            for warning in warnings:
                # Extract issue type from warning message
                issue_type = warning.split("(")[0].strip()
                issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1

        return issue_counts
