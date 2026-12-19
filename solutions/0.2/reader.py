"""Solution for Lab 0.2: Robust File Reader.

This is the reference implementation. Students implement their own
version in modules/L0/python_data/lab/reader.py.
"""

import logging
from collections.abc import Iterator
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_ENCODING_FALLBACKS = [
    "utf-8",
    "utf-8-sig",
    "latin-1",
    "cp1252",
    "iso-8859-15",
]


class RobustReader:
    """Read files with encoding fallback and graceful error handling.

    This reader tries multiple encodings when opening a file, and can
    handle individual bad lines without failing the entire read.
    """

    def __init__(
        self,
        encoding_fallbacks: list[str] | None = None,
        skip_blank_lines: bool = False,
        max_line_length: int = 100_000,
    ) -> None:
        """Initialize the robust reader.

        Args:
            encoding_fallbacks: Encodings to try, in order.
            skip_blank_lines: If True, skip empty lines.
            max_line_length: Lines longer than this trigger a warning.
        """
        self.encoding_fallbacks = encoding_fallbacks or DEFAULT_ENCODING_FALLBACKS
        self.skip_blank_lines = skip_blank_lines
        self.max_line_length = max_line_length

    def detect_encoding(self, path: Path) -> tuple[str, list[str]]:
        """Detect the best encoding for a file.

        Args:
            path: Path to the file to analyze.

        Returns:
            Tuple of (encoding_name, warnings).
        """
        warnings: list[str] = []

        for encoding in self.encoding_fallbacks:
            try:
                with open(path, encoding=encoding, errors="strict") as f:
                    f.read()
                    return encoding, warnings
            except UnicodeDecodeError:
                warnings.append(f"Encoding {encoding} failed")
                continue

        warnings.append(
            f"No encoding worked cleanly; using {self.encoding_fallbacks[0]} "
            "with replacement characters"
        )
        return self.encoding_fallbacks[0], warnings

    def read_lines(self, path: Path) -> Iterator[tuple[int, str, list[str]]]:
        """Read lines from a file with robust error handling.

        Args:
            path: Path to the file to read.

        Yields:
            Tuples of (line_num, content, warnings) for each line.
        """
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {path}")

        encoding, detect_warnings = self.detect_encoding(path)
        if detect_warnings:
            logger.info(f"Encoding detection for {path}: {detect_warnings}")

        with open(path, encoding=encoding, errors="replace") as f:
            for line_num, raw_line in enumerate(f, start=1):
                line_warnings: list[str] = []

                content = raw_line.rstrip("\n\r")

                # Check for replacement characters (indicates encoding issues)
                if "\ufffd" in content:
                    line_warnings.append(
                        "Line contains replacement characters (encoding issue)"
                    )

                # Check for null bytes
                if "\x00" in content:
                    line_warnings.append("Line contains null bytes")
                    content = content.replace("\x00", "")

                # Check for control characters (except tab)
                control_chars = [c for c in content if ord(c) < 32 and c not in "\t"]
                if control_chars:
                    line_warnings.append(
                        f"Line contains {len(control_chars)} control character(s)"
                    )
                    content = "".join(c for c in content if ord(c) >= 32 or c == "\t")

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

        Args:
            path: Path to the file to read.

        Returns:
            Tuple of (lines, warnings_by_line).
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

        Args:
            path: Path to the file to analyze.

        Returns:
            Dictionary mapping issue type to count.
        """
        issue_counts: dict[str, int] = {}

        for _, _, warnings in self.read_lines(path):
            for warning in warnings:
                issue_type = warning.split("(")[0].strip()
                issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1

        return issue_counts
