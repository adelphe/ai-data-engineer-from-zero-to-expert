"""Your workstation functions.

This module contains functions you need to implement for Lab 0.1.
Each function has a TODO comment that tells you which test verifies it.

Implement the functions to make the tests pass!
"""

from pathlib import Path


def hello() -> str:
    """Return the course greeting.

    TODO: Implement this function (test_hello_data_engineer)

    Returns:
        The exact string "Hello, Data Engineer!"
    """
    # Your code here
    pass


def northpeak_welcome(name: str) -> str:
    """Return a welcome message for a new team member.

    TODO: Implement this function (test_northpeak_welcome, test_welcome_edge_cases)

    Args:
        name: The name of the new team member. May be empty or whitespace.

    Returns:
        A welcome message in the format "Welcome to Northpeak Outfitters, {name}!"
        If name is empty or whitespace, still include "Northpeak Outfitters".
    """
    # Your code here
    pass


def count_files(directory: Path) -> int:
    """Count the number of files in a directory (not recursive).

    TODO: Implement this function (test_count_files, test_count_files_empty)

    Args:
        directory: Path to the directory to count files in.

    Returns:
        The number of files (not directories) in the given directory.
        Does not count files in subdirectories.
    """
    # Your code here
    pass
