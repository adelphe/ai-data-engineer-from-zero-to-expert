"""Version control and content-addressed storage for datasets.

This module provides tools for versioning data reproducibly:
- ContentAddressedStore: Hash-based storage for reproducible snapshots
- Change: Represents differences between versions
- DVC wrapper functions for production use

Introduced in Module 1.5 (Versioning, reproducibility & lakehouse).
"""

from aide.version.cas import Change, ChangeType, ContentAddressedStore, Snapshot

__all__ = [
    "Change",
    "ChangeType",
    "ContentAddressedStore",
    "Snapshot",
]
