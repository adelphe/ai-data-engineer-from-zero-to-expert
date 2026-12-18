"""Solution for Lab 0.1 — Your Workstation.

This is the reference implementation. Do not peek unless you've
tried the lab yourself first!
"""

from pathlib import Path


def hello() -> str:
    """Return the course greeting.

    Returns:
        The exact string "Hello, Data Engineer!"
    """
    return "Hello, Data Engineer!"


def northpeak_welcome(name: str) -> str:
    """Return a welcome message for a new team member.

    Args:
        name: The name of the new team member. May be empty or whitespace.

    Returns:
        A welcome message in the format "Welcome to Northpeak Outfitters, {name}!"
    """
    # Handle empty or whitespace-only names gracefully
    name = name.strip()
    if name:
        return f"Welcome to Northpeak Outfitters, {name}!"
    return "Welcome to Northpeak Outfitters!"


def count_files(directory: Path) -> int:
    """Count the number of files in a directory (not recursive).

    Args:
        directory: Path to the directory to count files in.

    Returns:
        The number of files (not directories) in the given directory.
    """
    if not directory.exists() or not directory.is_dir():
        return 0

    # iterdir() yields all entries, we filter to files only
    return sum(1 for entry in directory.iterdir() if entry.is_file())
