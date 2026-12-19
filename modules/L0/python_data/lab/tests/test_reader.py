"""Tests for Lab 0.2: Robust File Reader.

These tests verify that the RobustReader handles encoding issues,
bad lines, and other file problems gracefully.
"""

import tempfile
from pathlib import Path

import pytest

# Import from the lab module (starter code that students complete)
from modules.L0.python_data.lab.reader import RobustReader


@pytest.fixture
def temp_dir():
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield Path(tmpdir)


@pytest.fixture
def utf8_file(temp_dir):
    """Create a simple UTF-8 encoded file."""
    path = temp_dir / "utf8.txt"
    path.write_text("line1\nline2\nline3\n", encoding="utf-8")
    return path


@pytest.fixture
def latin1_file(temp_dir):
    """Create a file with Latin-1 encoding (German umlauts)."""
    path = temp_dir / "latin1.txt"
    # Write bytes directly to ensure Latin-1 encoding
    content = "Müller\nSchröder\nGöttingen\n"
    path.write_bytes(content.encode("latin-1"))
    return path


@pytest.fixture
def mixed_encoding_file(temp_dir):
    """Create a file that fails UTF-8 but works with Latin-1."""
    path = temp_dir / "mixed.txt"
    # Byte 0xf6 is 'ö' in Latin-1 but invalid UTF-8 start byte
    path.write_bytes(b"Good line\nM\xf6ller GmbH\nAnother line\n")
    return path


@pytest.fixture
def file_with_nulls(temp_dir):
    """Create a file with null bytes."""
    path = temp_dir / "nulls.txt"
    path.write_bytes(b"line1\nhas\x00null\x00bytes\nline3\n")
    return path


@pytest.fixture
def file_with_control_chars(temp_dir):
    """Create a file with control characters."""
    path = temp_dir / "control.txt"
    # Control chars: \x01 (SOH), \x1f (US), but NOT \t (tab)
    path.write_bytes(b"normal\nhas\x01control\x1fchars\nwith\ttab\n")
    return path


@pytest.fixture
def file_with_replacement_chars(temp_dir):
    """Create a file that will have replacement characters after decode."""
    path = temp_dir / "replacement.txt"
    # Invalid UTF-8 sequence that will be replaced
    path.write_bytes(b"good\nbad \xff\xfe bytes\ngood\n")
    return path


# =============================================================================
# Test: detect_encoding (20 points)
# =============================================================================


def test_detect_encoding_utf8(utf8_file):
    """Test that UTF-8 is detected for clean UTF-8 files. (10 points)"""
    reader = RobustReader()
    encoding, warnings = reader.detect_encoding(utf8_file)

    assert encoding == "utf-8", f"Expected 'utf-8', got '{encoding}'"
    # UTF-8 should work on first try, so minimal warnings
    assert len([w for w in warnings if "failed" in w.lower()]) == 0


def test_detect_encoding_fallback(mixed_encoding_file):
    """Test fallback to Latin-1 when UTF-8 fails. (10 points)"""
    reader = RobustReader(encoding_fallbacks=["utf-8", "latin-1"])
    encoding, warnings = reader.detect_encoding(mixed_encoding_file)

    # Should fall back to latin-1
    assert encoding == "latin-1", f"Expected 'latin-1', got '{encoding}'"
    # Should have a warning about UTF-8 failing
    assert any("utf-8" in w.lower() and "failed" in w.lower() for w in warnings)


# =============================================================================
# Test: read_lines basic functionality (20 points)
# =============================================================================


def test_read_lines_basic(utf8_file):
    """Test basic line reading functionality. (15 points)"""
    reader = RobustReader()
    results = list(reader.read_lines(utf8_file))

    assert len(results) == 3, f"Expected 3 lines, got {len(results)}"

    # Check structure of results
    for line_num, content, warnings in results:
        assert isinstance(line_num, int)
        assert isinstance(content, str)
        assert isinstance(warnings, list)


def test_read_lines_line_numbers(utf8_file):
    """Test that line numbers start at 1. (5 points)"""
    reader = RobustReader()
    results = list(reader.read_lines(utf8_file))

    line_nums = [r[0] for r in results]
    assert line_nums == [1, 2, 3], f"Expected [1, 2, 3], got {line_nums}"


# =============================================================================
# Test: Problem character handling (30 points)
# =============================================================================


def test_handles_replacement_chars(file_with_replacement_chars):
    """Test detection of replacement characters. (10 points)"""
    # Force UTF-8 encoding to produce replacement characters
    reader = RobustReader(encoding_fallbacks=["utf-8"])
    results = list(reader.read_lines(file_with_replacement_chars))

    # Find the line with replacement characters
    lines_with_warnings = [(ln, c, w) for ln, c, w in results if w]

    assert len(lines_with_warnings) > 0, "Should detect lines with encoding issues"

    # Check that warning mentions replacement characters
    all_warnings = [w for _, _, warnings in results for w in warnings]
    assert any("replacement" in w.lower() for w in all_warnings), (
        f"Should warn about replacement characters. Warnings: {all_warnings}"
    )


def test_handles_null_bytes(file_with_nulls):
    """Test handling of null bytes. (10 points)"""
    reader = RobustReader()
    results = list(reader.read_lines(file_with_nulls))

    # Find the line that had null bytes
    null_line_results = [
        (ln, c, w) for ln, c, w in results if any("null" in warning.lower() for warning in w)
    ]

    assert len(null_line_results) > 0, "Should detect null bytes"

    # Check that null bytes were removed from content
    for _, content, _ in null_line_results:
        assert "\x00" not in content, "Null bytes should be removed from content"


def test_handles_control_chars(file_with_control_chars):
    """Test handling of control characters. (10 points)"""
    reader = RobustReader()
    results = list(reader.read_lines(file_with_control_chars))

    # Find line with control chars (not the tab line)
    control_warnings = [
        (ln, c, w)
        for ln, c, w in results
        if any("control" in warning.lower() for warning in w)
    ]

    assert len(control_warnings) > 0, "Should detect control characters"

    # Check that control chars were removed but tab preserved
    tab_line = [c for _, c, _ in results if "tab" in c.lower()]
    assert len(tab_line) > 0, "Tab line should be present"
    assert "\t" in tab_line[0], "Tab character should be preserved"


# =============================================================================
# Test: Configuration options (10 points)
# =============================================================================


def test_skip_blank_lines(temp_dir):
    """Test skip_blank_lines option. (10 points)"""
    path = temp_dir / "blanks.txt"
    path.write_text("line1\n\n  \nline2\n", encoding="utf-8")

    # Without skip_blank_lines
    reader_keep = RobustReader(skip_blank_lines=False)
    results_keep = list(reader_keep.read_lines(path))
    assert len(results_keep) == 4, "Should keep all lines including blanks"

    # With skip_blank_lines
    reader_skip = RobustReader(skip_blank_lines=True)
    results_skip = list(reader_skip.read_lines(path))
    assert len(results_skip) == 2, "Should skip blank lines"


# =============================================================================
# Test: count_issues (10 points)
# =============================================================================


def test_count_issues(file_with_nulls):
    """Test issue counting functionality. (10 points)"""
    reader = RobustReader()

    # Count issues in file with nulls
    counts = reader.count_issues(file_with_nulls)
    assert isinstance(counts, dict), "count_issues should return a dict"
    assert len(counts) > 0, "Should count at least one issue type"

    # Verify null bytes are counted
    null_count = sum(v for k, v in counts.items() if "null" in k.lower())
    assert null_count > 0, "Should count null byte issues"


# =============================================================================
# Test: Error handling (5 points)
# =============================================================================


def test_missing_file():
    """Test that FileNotFoundError is raised for missing files. (5 points)"""
    reader = RobustReader()

    with pytest.raises(FileNotFoundError):
        list(reader.read_lines(Path("/nonexistent/file.txt")))


# =============================================================================
# Test: Type hints (5 points)
# =============================================================================


def test_type_hints():
    """Verify type hints are present on key methods. (5 points)"""
    import inspect

    reader = RobustReader()

    # Check detect_encoding signature
    sig = inspect.signature(reader.detect_encoding)
    assert "path" in sig.parameters
    assert sig.return_annotation != inspect.Signature.empty, (
        "detect_encoding should have return type hint"
    )

    # Check read_lines signature
    sig = inspect.signature(reader.read_lines)
    assert "path" in sig.parameters
    assert sig.return_annotation != inspect.Signature.empty, (
        "read_lines should have return type hint"
    )

    # Check count_issues signature
    sig = inspect.signature(reader.count_issues)
    assert "path" in sig.parameters
    assert sig.return_annotation != inspect.Signature.empty, (
        "count_issues should have return type hint"
    )
