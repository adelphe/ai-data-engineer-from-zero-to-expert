"""File I/O utilities for robust data ingestion.

This module provides tools for reading files with common encoding issues,
format detection, and graceful error handling.

Introduced in module 0.2, extended in 1.2 and 2.3.
"""

from .reader import RobustReader

__all__ = ["RobustReader"]
