"""Connectors for syncing data from external sources.

This package provides connectors for pulling data from various sources:
- Wiki pages
- Chat channels
- Drive files
- Email messages
- Support tickets

Each connector supports:
- Cursor-based incremental sync
- Permission tracking (F4: Access Control)
- Change detection (creates, updates, deletes)
- Rate limit handling with exponential backoff

Introduced in Module 2.2 (Connectors & Sync).
"""

from aide.connectors.base import (
    Change,
    ChangeType,
    Connector,
    ConnectorConfig,
    Document,
    Permission,
    SyncCheckpoint,
    SyncResult,
    SyncState,
)
from aide.connectors.drive import DriveConnector
from aide.connectors.sync import IncrementalSync, SyncManager
from aide.connectors.tickets import TicketsConnector
from aide.connectors.wiki import WikiConnector

__all__ = [
    # Base classes
    "Connector",
    "ConnectorConfig",
    "Document",
    "Permission",
    "Change",
    "ChangeType",
    "SyncCheckpoint",
    "SyncResult",
    "SyncState",
    # Connectors
    "WikiConnector",
    "DriveConnector",
    "TicketsConnector",
    # Sync
    "IncrementalSync",
    "SyncManager",
]
