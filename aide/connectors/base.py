"""Base classes for source connectors.

This module defines the common interface for all source connectors:
- Document: A piece of content with metadata and permissions
- Permission: Access control information
- Change: A modification to a document (create, update, delete)
- Connector: Protocol for source-specific implementations
- SyncCheckpoint: State for resumable sync

Introduced in Module 2.2 (Connectors & Sync).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from pathlib import Path
from typing import Any, Protocol


class ChangeType(StrEnum):
    """Type of change to a document."""

    CREATED = "created"
    UPDATED = "updated"
    DELETED = "deleted"
    PERMISSION_CHANGED = "permission_changed"


@dataclass
class Permission:
    """Access control information for a document.

    Attributes:
        principal: User ID, group ID, or "public".
        level: Access level (read, write, admin).
        inherited: Whether inherited from parent.
        granted_at: When the permission was granted.
    """

    principal: str
    level: str  # read, write, admin
    inherited: bool = False
    granted_at: datetime | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "principal": self.principal,
            "level": self.level,
            "inherited": self.inherited,
            "granted_at": self.granted_at.isoformat() if self.granted_at else None,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Permission:
        """Create from dictionary."""
        return cls(
            principal=data["principal"],
            level=data["level"],
            inherited=data.get("inherited", False),
            granted_at=datetime.fromisoformat(data["granted_at"]) if data.get("granted_at") else None,
        )


@dataclass
class Document:
    """A document from a source with content and metadata.

    Attributes:
        id: Unique identifier in the source system.
        source: Name of the source (wiki, drive, etc.).
        title: Document title.
        content: Document content (text, HTML, etc.).
        content_type: MIME type of content.
        permissions: List of access permissions.
        created_at: When the document was created.
        updated_at: When the document was last modified.
        content_hash: SHA-256 hash of content for change detection.
        metadata: Additional source-specific metadata.
    """

    id: str
    source: str
    title: str
    content: str
    content_type: str
    permissions: list[Permission]
    created_at: datetime
    updated_at: datetime
    content_hash: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Compute content hash if not provided."""
        if not self.content_hash:
            self.content_hash = hashlib.sha256(self.content.encode()).hexdigest()

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "source": self.source,
            "title": self.title,
            "content": self.content,
            "content_type": self.content_type,
            "permissions": [p.to_dict() for p in self.permissions],
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "content_hash": self.content_hash,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Document:
        """Create from dictionary."""
        return cls(
            id=data["id"],
            source=data["source"],
            title=data["title"],
            content=data["content"],
            content_type=data["content_type"],
            permissions=[Permission.from_dict(p) for p in data["permissions"]],
            created_at=datetime.fromisoformat(data["created_at"]),
            updated_at=datetime.fromisoformat(data["updated_at"]),
            content_hash=data.get("content_hash", ""),
            metadata=data.get("metadata", {}),
        )


@dataclass
class Change:
    """A change to a document.

    Attributes:
        document_id: ID of the affected document.
        change_type: Type of change (created, updated, deleted, permission_changed).
        timestamp: When the change occurred.
        document: The document after the change (None for deletes).
        previous_content_hash: Hash before the change (for updates).
        permission_changes: Details of permission changes.
    """

    document_id: str
    change_type: ChangeType
    timestamp: datetime
    document: Document | None = None
    previous_content_hash: str | None = None
    permission_changes: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "document_id": self.document_id,
            "change_type": self.change_type.value,
            "timestamp": self.timestamp.isoformat(),
            "document": self.document.to_dict() if self.document else None,
            "previous_content_hash": self.previous_content_hash,
            "permission_changes": self.permission_changes,
        }


@dataclass
class SyncCheckpoint:
    """Checkpoint for resumable incremental sync.

    Attributes:
        source: Source name.
        cursor: Opaque cursor from the source API.
        last_sync_at: When sync was last run.
        documents_synced: Number of documents synced.
        last_document_id: ID of last synced document.
        metadata: Additional checkpoint data.
    """

    source: str
    cursor: str | None
    last_sync_at: datetime
    documents_synced: int = 0
    last_document_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "source": self.source,
            "cursor": self.cursor,
            "last_sync_at": self.last_sync_at.isoformat(),
            "documents_synced": self.documents_synced,
            "last_document_id": self.last_document_id,
            "metadata": self.metadata,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> SyncCheckpoint:
        """Create from dictionary."""
        return cls(
            source=data["source"],
            cursor=data.get("cursor"),
            last_sync_at=datetime.fromisoformat(data["last_sync_at"]),
            documents_synced=data.get("documents_synced", 0),
            last_document_id=data.get("last_document_id"),
            metadata=data.get("metadata", {}),
        )

    def save(self, path: Path) -> None:
        """Save checkpoint to file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump(self.to_dict(), f, indent=2)

    @classmethod
    def load(cls, path: Path) -> SyncCheckpoint | None:
        """Load checkpoint from file, or None if not exists."""
        if not path.exists():
            return None
        with open(path) as f:
            return cls.from_dict(json.load(f))


@dataclass
class SyncResult:
    """Result of a sync operation.

    Attributes:
        source: Source name.
        started_at: When sync started.
        completed_at: When sync completed.
        documents_fetched: Number of documents fetched.
        documents_created: Number of new documents.
        documents_updated: Number of updated documents.
        documents_deleted: Number of deleted documents.
        permission_changes: Number of permission changes.
        errors: List of errors encountered.
        checkpoint: Checkpoint for next sync.
    """

    source: str
    started_at: datetime
    completed_at: datetime
    documents_fetched: int = 0
    documents_created: int = 0
    documents_updated: int = 0
    documents_deleted: int = 0
    permission_changes: int = 0
    errors: list[str] = field(default_factory=list)
    checkpoint: SyncCheckpoint | None = None

    @property
    def success(self) -> bool:
        """Whether sync completed without errors."""
        return len(self.errors) == 0

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary."""
        return {
            "source": self.source,
            "started_at": self.started_at.isoformat(),
            "completed_at": self.completed_at.isoformat(),
            "documents_fetched": self.documents_fetched,
            "documents_created": self.documents_created,
            "documents_updated": self.documents_updated,
            "documents_deleted": self.documents_deleted,
            "permission_changes": self.permission_changes,
            "errors": self.errors,
            "checkpoint": self.checkpoint.to_dict() if self.checkpoint else None,
        }


@dataclass
class SyncState:
    """Tracks known documents for change detection.

    Attributes:
        documents: Map of document ID to content hash.
        permissions: Map of document ID to permission hash.
        last_updated: When state was last updated.
    """

    documents: dict[str, str] = field(default_factory=dict)
    permissions: dict[str, str] = field(default_factory=dict)
    last_updated: datetime | None = None

    def document_hash(self, doc_id: str) -> str | None:
        """Get stored content hash for a document."""
        return self.documents.get(doc_id)

    def permission_hash(self, doc_id: str) -> str | None:
        """Get stored permission hash for a document."""
        return self.permissions.get(doc_id)

    def update_document(self, doc: Document) -> None:
        """Update state with a document."""
        self.documents[doc.id] = doc.content_hash
        perm_str = json.dumps([p.to_dict() for p in doc.permissions], sort_keys=True)
        self.permissions[doc.id] = hashlib.sha256(perm_str.encode()).hexdigest()
        self.last_updated = datetime.now()

    def remove_document(self, doc_id: str) -> None:
        """Remove a document from state."""
        self.documents.pop(doc_id, None)
        self.permissions.pop(doc_id, None)
        self.last_updated = datetime.now()

    def save(self, path: Path) -> None:
        """Save state to file."""
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "w") as f:
            json.dump({
                "documents": self.documents,
                "permissions": self.permissions,
                "last_updated": self.last_updated.isoformat() if self.last_updated else None,
            }, f, indent=2)

    @classmethod
    def load(cls, path: Path) -> SyncState:
        """Load state from file, or empty state if not exists."""
        if not path.exists():
            return cls()
        with open(path) as f:
            data = json.load(f)
        return cls(
            documents=data.get("documents", {}),
            permissions=data.get("permissions", {}),
            last_updated=datetime.fromisoformat(data["last_updated"]) if data.get("last_updated") else None,
        )


@dataclass
class ConnectorConfig:
    """Configuration for a connector.

    Attributes:
        base_url: Base URL of the API.
        token: Authentication token.
        timeout: Request timeout in seconds.
        max_retries: Maximum retry attempts.
        retry_delay: Initial delay between retries.
        page_size: Number of items per page.
    """

    base_url: str
    token: str
    timeout: float = 30.0
    max_retries: int = 3
    retry_delay: float = 1.0
    page_size: int = 100


class Connector(Protocol):
    """Protocol for source connectors.

    Connectors fetch documents from external sources with support for:
    - Pagination
    - Incremental sync using cursors
    - Permission tracking
    - Change detection
    """

    @property
    def source_name(self) -> str:
        """Return the name of this source."""
        ...

    def list_documents(
        self,
        cursor: str | None = None,
        updated_since: datetime | None = None,
    ) -> tuple[list[Document], str | None]:
        """List documents with pagination.

        Args:
            cursor: Pagination cursor from previous call.
            updated_since: Only return documents updated after this time.

        Returns:
            Tuple of (documents, next_cursor). next_cursor is None if no more pages.
        """
        ...

    def get_document(self, doc_id: str) -> Document | None:
        """Get a single document by ID.

        Args:
            doc_id: Document ID.

        Returns:
            Document or None if not found.
        """
        ...

    def get_changes(
        self,
        cursor: str | None = None,
    ) -> tuple[list[Change], str | None]:
        """Get changes since cursor.

        Args:
            cursor: Change log cursor from previous call.

        Returns:
            Tuple of (changes, next_cursor).
        """
        ...

    def sync_all(
        self,
        checkpoint: SyncCheckpoint | None = None,
        state: SyncState | None = None,
    ) -> Iterator[Change]:
        """Sync all documents and yield changes.

        Args:
            checkpoint: Resume from this checkpoint.
            state: Known document state for change detection.

        Yields:
            Change objects for each modification detected.
        """
        ...
