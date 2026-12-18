"""Tests for module 0.1 — Your Workstation.

These tests verify that your environment is set up correctly and that
you can implement simple functions following the test-driven workflow.
"""

import tempfile
from pathlib import Path

import pytest


class TestHelloDataEngineer:
    """Test the hello() function (25 points)."""

    def test_hello_data_engineer(self):
        """The hello function returns the exact course greeting."""
        from modules.L0.workstation.lab.workstation import hello

        result = hello()
        assert result == "Hello, Data Engineer!", (
            f"Expected 'Hello, Data Engineer!' but got '{result}'"
        )


class TestNorthpeakWelcome:
    """Tests for the northpeak_welcome() function (40 points total)."""

    def test_northpeak_welcome(self):
        """Welcome message includes the name and company (25 points)."""
        from modules.L0.workstation.lab.workstation import northpeak_welcome

        result = northpeak_welcome("Alice")
        assert result == "Welcome to Northpeak Outfitters, Alice!", (
            f"Expected 'Welcome to Northpeak Outfitters, Alice!' but got '{result}'"
        )

    def test_welcome_edge_cases(self):
        """Welcome handles empty strings and whitespace (15 points)."""
        from modules.L0.workstation.lab.workstation import northpeak_welcome

        # Empty name should still work
        result_empty = northpeak_welcome("")
        assert "Northpeak Outfitters" in result_empty, (
            "Welcome message should contain 'Northpeak Outfitters'"
        )

        # Whitespace-only name should be handled
        result_whitespace = northpeak_welcome("   ")
        assert "Northpeak Outfitters" in result_whitespace


class TestCountFiles:
    """Tests for the count_files() function (35 points total)."""

    def test_count_files(self):
        """Count returns correct number of files (20 points)."""
        from modules.L0.workstation.lab.workstation import count_files

        with tempfile.TemporaryDirectory() as tmpdir:
            tmppath = Path(tmpdir)

            # Create 3 files
            (tmppath / "file1.txt").write_text("hello")
            (tmppath / "file2.txt").write_text("world")
            (tmppath / "file3.py").write_text("print('hi')")

            result = count_files(tmppath)
            assert result == 3, f"Expected 3 files but count_files returned {result}"

    def test_count_files_empty(self):
        """Count returns 0 for empty directory (15 points)."""
        from modules.L0.workstation.lab.workstation import count_files

        with tempfile.TemporaryDirectory() as tmpdir:
            tmppath = Path(tmpdir)
            result = count_files(tmppath)
            assert result == 0, f"Expected 0 files but count_files returned {result}"

    def test_count_files_ignores_subdirectories(self):
        """Count should not count subdirectories as files (bonus verification)."""
        from modules.L0.workstation.lab.workstation import count_files

        with tempfile.TemporaryDirectory() as tmpdir:
            tmppath = Path(tmpdir)

            # Create 2 files and 1 subdirectory
            (tmppath / "file1.txt").write_text("hello")
            (tmppath / "file2.txt").write_text("world")
            subdir = tmppath / "subdir"
            subdir.mkdir()
            (subdir / "nested.txt").write_text("nested")

            result = count_files(tmppath)
            assert result == 2, (
                f"Expected 2 files (not counting subdir or its contents) "
                f"but count_files returned {result}"
            )
