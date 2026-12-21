"""Lakehouse table management with Apache Iceberg.

This module provides tools for managing lakehouse tables:
- IcebergTableManager: Create and manage Iceberg tables
- Time travel queries for historical data access
- Schema evolution tracking

Iceberg tables provide:
- Time travel: Query data as of any snapshot
- Schema evolution: Add/remove columns without rewrites
- ACID transactions: Safe concurrent access
- Hidden partitioning: Partition without exposing to queries

Introduced in Module 1.5 (Versioning, reproducibility & lakehouse).
"""

from aide.lakehouse.tables import (
    IcebergTableManager,
    TableSnapshot,
    SchemaEvolution,
)

__all__ = [
    "IcebergTableManager",
    "TableSnapshot",
    "SchemaEvolution",
]
