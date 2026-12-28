"""Sync orchestration for multi-source document ingestion.

This module provides:
- IncrementalSync: Single-source sync with checkpointing
- SyncManager: Multi-source orchestration with deduplication

Introduced in Module 2.2 (Connectors & Sync).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Protocol

from aide.connectors.base import (
    Change,
    ChangeType,
    Connector,
    Document,
    SyncCheckpoint,
    SyncResult,
    SyncState,
)


class DocumentStore(Protocol):
    """Protocol for document storage backends."""

    def upsert(self, doc: Document) -> None:
        """Insert or update a document."""
        ...

    def delete(self, doc_id: str, source: str) -> None:
        """Delete a document."""
        ...

    def get(self, doc_id: str, source: str) -> Document | None:
        """Get a document by ID and source."""
        ...

    def find_duplicates(self, content_hash: str) -> list[Document]:
        """Find documents with the same content hash."""
        ...


@dataclass
class IncrementalSync:
    """Manages incremental sync for a single source.

    Handles checkpointing and state management to enable resumable
    sync operations.

    Example:
        >>> sync = IncrementalSync(
        ...     connector=wiki_connector,
        ...     state_dir=Path("sync_state/wiki"),
        ... )
        >>> result = sync.run()
        >>> print(f"Synced {result.documents_fetched} documents")
    """

    connector: Connector
    state_dir: Path
    document_store: DocumentStore | None = None

    def __post_init__(self) -> None:
        """Initialize state directory."""
        self.state_dir.mkdir(parents=True, exist_ok=True)

    @property
    def checkpoint_path(self) -> Path:
        """Path to checkpoint file."""
        return self.state_dir / "checkpoint.json"

    @property
    def state_path(self) -> Path:
        """Path to state file."""
        return self.state_dir / "state.json"

    def load_checkpoint(self) -> SyncCheckpoint | None:
        """Load checkpoint from disk."""
        return SyncCheckpoint.load(self.checkpoint_path)

    def load_state(self) -> SyncState:
        """Load state from disk."""
        return SyncState.load(self.state_path)

    def run(
        self,
        on_change: callable[[Change], None] | None = None,
    ) -> SyncResult:
        """Run incremental sync.

        Args:
            on_change: Callback for each change detected.

        Returns:
            SyncResult with sync statistics.
        """
        started_at = datetime.now()
        checkpoint = self.load_checkpoint()
        state = self.load_state()

        result = SyncResult(
            source=self.connector.source_name,
            started_at=started_at,
            completed_at=started_at,  # Will be updated
        )

        try:
            for change in self.connector.sync_all(checkpoint=checkpoint, state=state):
                result.documents_fetched += 1

                if change.change_type == ChangeType.CREATED:
                    result.documents_created += 1
                elif change.change_type == ChangeType.UPDATED:
                    result.documents_updated += 1
                elif change.change_type == ChangeType.DELETED:
                    result.documents_deleted += 1
                elif change.change_type == ChangeType.PERMISSION_CHANGED:
                    result.permission_changes += 1

                # Store document if store is configured
                if self.document_store:
                    if change.change_type == ChangeType.DELETED:
                        self.document_store.delete(change.document_id, self.connector.source_name)
                    elif change.document:
                        self.document_store.upsert(change.document)

                # Call change callback
                if on_change:
                    on_change(change)

            # Save state
            state.save(self.state_path)

            # Save checkpoint
            new_checkpoint = SyncCheckpoint(
                source=self.connector.source_name,
                cursor=None,  # Will be set by connector if applicable
                last_sync_at=datetime.now(),
                documents_synced=result.documents_fetched,
            )
            new_checkpoint.save(self.checkpoint_path)
            result.checkpoint = new_checkpoint

        except Exception as e:
            result.errors.append(str(e))

        result.completed_at = datetime.now()
        return result


@dataclass
class DuplicateInfo:
    """Information about a duplicate document.

    Attributes:
        content_hash: Hash of the duplicate content.
        documents: List of documents with this hash.
        kept_document_id: ID of the document to keep (canonical).
    """

    content_hash: str
    documents: list[tuple[str, str]]  # (source, doc_id) pairs
    kept_document_id: tuple[str, str] | None = None


@dataclass
class SyncManager:
    """Manages multi-source sync with cross-source deduplication.

    Orchestrates sync across multiple sources and detects duplicates
    based on content hashing.

    Example:
        >>> manager = SyncManager(
        ...     connectors={"wiki": wiki_conn, "drive": drive_conn},
        ...     state_dir=Path("sync_state"),
        ... )
        >>> results = manager.sync_all()
        >>> for source, result in results.items():
        ...     print(f"{source}: {result.documents_fetched} docs")
    """

    connectors: dict[str, Connector]
    state_dir: Path
    document_store: DocumentStore | None = None

    # Track content hashes for deduplication
    _content_hashes: dict[str, list[tuple[str, str]]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Initialize state directory."""
        self.state_dir.mkdir(parents=True, exist_ok=True)

    def _source_state_dir(self, source: str) -> Path:
        """Get state directory for a source."""
        return self.state_dir / source

    def sync_source(
        self,
        source: str,
        on_change: callable[[Change], None] | None = None,
    ) -> SyncResult:
        """Sync a single source.

        Args:
            source: Source name.
            on_change: Callback for each change.

        Returns:
            SyncResult for this source.
        """
        connector = self.connectors.get(source)
        if not connector:
            raise ValueError(f"Unknown source: {source}")

        sync = IncrementalSync(
            connector=connector,
            state_dir=self._source_state_dir(source),
            document_store=self.document_store,
        )

        def track_hash(change: Change) -> None:
            """Track content hash for deduplication."""
            if change.document:
                h = change.document.content_hash
                if h not in self._content_hashes:
                    self._content_hashes[h] = []
                entry = (change.document.source, change.document.id)
                if entry not in self._content_hashes[h]:
                    self._content_hashes[h].append(entry)

            if on_change:
                on_change(change)

        return sync.run(on_change=track_hash)

    def sync_all(
        self,
        on_change: callable[[Change], None] | None = None,
    ) -> dict[str, SyncResult]:
        """Sync all sources.

        Args:
            on_change: Callback for each change across all sources.

        Returns:
            Dictionary of source name to SyncResult.
        """
        results = {}
        for source in self.connectors:
            results[source] = self.sync_source(source, on_change)
        return results

    def find_duplicates(self, min_duplicates: int = 2) -> list[DuplicateInfo]:
        """Find cross-source duplicates.

        Args:
            min_duplicates: Minimum number of copies to be considered duplicate.

        Returns:
            List of DuplicateInfo for each set of duplicates.
        """
        duplicates = []
        for content_hash, locations in self._content_hashes.items():
            if len(locations) >= min_duplicates:
                # Pick the first document as canonical
                # In practice, you might prefer one source over another
                kept = locations[0] if locations else None

                duplicates.append(DuplicateInfo(
                    content_hash=content_hash,
                    documents=locations,
                    kept_document_id=kept,
                ))

        return duplicates

    def deduplicate(
        self,
        strategy: str = "keep_first",
    ) -> list[tuple[str, str]]:
        """Remove duplicate documents across sources.

        Args:
            strategy: How to choose which copy to keep:
                - "keep_first": Keep first encountered
                - "prefer_wiki": Prefer wiki as canonical source
                - "prefer_recent": Keep most recently updated

        Returns:
            List of (source, doc_id) pairs that were removed.
        """
        removed = []
        duplicates = self.find_duplicates()

        for dup in duplicates:
            # Determine which to keep based on strategy
            if strategy == "prefer_wiki":
                wiki_docs = [d for d in dup.documents if d[0] == "wiki"]
                kept = wiki_docs[0] if wiki_docs else dup.documents[0]
            elif strategy == "prefer_recent":
                # Would need to track timestamps
                kept = dup.documents[0]
            else:  # keep_first
                kept = dup.documents[0]

            dup.kept_document_id = kept

            # Remove all except kept
            for source, doc_id in dup.documents:
                if (source, doc_id) != kept:
                    if self.document_store:
                        self.document_store.delete(doc_id, source)
                    removed.append((source, doc_id))

        return removed


class InMemoryDocumentStore:
    """Simple in-memory document store for testing.

    Example:
        >>> store = InMemoryDocumentStore()
        >>> store.upsert(doc)
        >>> found = store.get(doc.id, doc.source)
    """

    def __init__(self) -> None:
        self._documents: dict[tuple[str, str], Document] = {}
        self._by_hash: dict[str, list[tuple[str, str]]] = {}

    def upsert(self, doc: Document) -> None:
        """Insert or update a document."""
        key = (doc.source, doc.id)

        # Remove from old hash index if exists
        old_doc = self._documents.get(key)
        if old_doc and old_doc.content_hash in self._by_hash:
            self._by_hash[old_doc.content_hash] = [
                k for k in self._by_hash[old_doc.content_hash] if k != key
            ]

        # Store document
        self._documents[key] = doc

        # Add to hash index
        if doc.content_hash not in self._by_hash:
            self._by_hash[doc.content_hash] = []
        if key not in self._by_hash[doc.content_hash]:
            self._by_hash[doc.content_hash].append(key)

    def delete(self, doc_id: str, source: str) -> None:
        """Delete a document."""
        key = (source, doc_id)
        doc = self._documents.pop(key, None)
        if doc and doc.content_hash in self._by_hash:
            self._by_hash[doc.content_hash] = [
                k for k in self._by_hash[doc.content_hash] if k != key
            ]

    def get(self, doc_id: str, source: str) -> Document | None:
        """Get a document by ID and source."""
        return self._documents.get((source, doc_id))

    def find_duplicates(self, content_hash: str) -> list[Document]:
        """Find documents with the same content hash."""
        keys = self._by_hash.get(content_hash, [])
        return [self._documents[k] for k in keys if k in self._documents]

    def all_documents(self) -> list[Document]:
        """Get all stored documents."""
        return list(self._documents.values())

    def count(self) -> int:
        """Get total document count."""
        return len(self._documents)
