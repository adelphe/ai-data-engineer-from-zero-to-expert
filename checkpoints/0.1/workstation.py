"""Checkpoint for Lab 0.1 — Your Workstation.

This checkpoint provides a working implementation so you can continue
to the next module. Try to understand the code before moving on!
"""

from pathlib import Path


def hello() -> str:
    """Return the course greeting."""
    return "Hello, Data Engineer!"


def northpeak_welcome(name: str) -> str:
    """Return a welcome message for a new team member."""
    name = name.strip()
    if name:
        return f"Welcome to Northpeak Outfitters, {name}!"
    return "Welcome to Northpeak Outfitters!"


def count_files(directory: Path) -> int:
    """Count the number of files in a directory (not recursive)."""
    if not directory.exists() or not directory.is_dir():
        return 0
    return sum(1 for entry in directory.iterdir() if entry.is_file())
