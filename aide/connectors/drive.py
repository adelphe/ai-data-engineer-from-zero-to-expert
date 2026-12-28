"""Drive connector for syncing files from a drive-like storage.

This connector fetches files with their content and permissions,
supporting incremental sync via the change log and permission tracking.

Introduced in Module 2.2 (Connectors & Sync).
"""

from __future__ import annotations

import hashlib
import json
import time
from collections.abc import Iterator
from datetime import datetime
from typing import Any

import httpx

from aide.connectors.base import (
    Change,
    ChangeType,
    ConnectorConfig,
    Document,
    Permission,
    SyncCheckpoint,
    SyncState,
)


class DriveConnector:
    """Connector for drive-like file storage.

    Example:
        >>> config = ConnectorConfig(
        ...     base_url="http://localhost:9003",
        ...     token="service",
        ... )
        >>> drive = DriveConnector(config)
        >>> docs, cursor = drive.list_documents()
        >>> for doc in docs:
        ...     print(f"{doc.id}: {doc.title}")
    """

    def __init__(self, config: ConnectorConfig) -> None:
        """Initialize the drive connector.

        Args:
            config: Connector configuration.
        """
        self.config = config
        self._client = httpx.Client(
            base_url=config.base_url,
            headers={"Authorization": f"Bearer {config.token}"},
            timeout=config.timeout,
        )

    @property
    def source_name(self) -> str:
        """Return the name of this source."""
        return "drive"

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make a request with retry logic."""
        attempt = 0
        delay = self.config.retry_delay

        while attempt < self.config.max_retries:
            try:
                response = self._client.request(method, path, params=params)

                if response.status_code == 429:
                    retry_after = int(response.headers.get("Retry-After", delay))
                    time.sleep(retry_after)
                    attempt += 1
                    continue

                response.raise_for_status()
                return response.json()

            except httpx.HTTPStatusError as e:
                if e.response.status_code >= 500 and attempt < self.config.max_retries - 1:
                    time.sleep(delay)
                    delay *= 2
                    attempt += 1
                    continue
                raise

    def _file_to_document(self, file: dict[str, Any], content: str = "") -> Document:
        """Convert API file response to Document."""
        # Parse permissions
        perm_list = file.get("permissions", [])
        permissions = []

        if isinstance(perm_list, list):
            for perm in perm_list:
                if isinstance(perm, str):
                    # Simple permission string like "read", "write"
                    permissions.append(Permission(principal="authenticated", level=perm))
                elif isinstance(perm, dict):
                    permissions.append(Permission(
                        principal=perm.get("principal", "unknown"),
                        level=perm.get("level", "read"),
                        inherited=perm.get("inherited", False),
                    ))

        # Owner also has permissions
        owner = file.get("owner")
        if owner:
            permissions.append(Permission(principal=owner, level="admin"))

        return Document(
            id=file["id"],
            source=self.source_name,
            title=file.get("name", ""),
            content=content,
            content_type=file.get("mime_type", "application/octet-stream"),
            permissions=permissions,
            created_at=datetime.fromisoformat(file["created_at"]),
            updated_at=datetime.fromisoformat(file["updated_at"]),
            metadata={
                "path": file.get("path"),
                "size_bytes": file.get("size_bytes"),
                "owner": owner,
            },
        )

    def list_documents(
        self,
        cursor: str | None = None,
        updated_since: datetime | None = None,  # noqa: ARG002
        path_prefix: str | None = None,
    ) -> tuple[list[Document], str | None]:
        """List files with pagination.

        Args:
            cursor: Pagination cursor from previous call.
            updated_since: Only return files updated after this time.
            path_prefix: Only return files under this path.

        Returns:
            Tuple of (documents, next_cursor).
        """
        params: dict[str, Any] = {"limit": self.config.page_size}
        if cursor:
            params["cursor"] = cursor
        if path_prefix:
            params["path_prefix"] = path_prefix

        response = self._request("GET", "/files", params)

        documents = [self._file_to_document(f) for f in response["data"]]
        next_cursor = response.get("next_cursor")

        return documents, next_cursor

    def get_document(self, doc_id: str) -> Document | None:
        """Get a single file by ID with content.

        Args:
            doc_id: File ID.

        Returns:
            Document or None if not found.
        """
        try:
            # Get metadata
            file = self._request("GET", f"/files/{doc_id}")

            # Get content
            content_response = self._request("GET", f"/files/{doc_id}/content")
            content = content_response.get("content", "")

            return self._file_to_document(file, content)

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise

    def get_changes(
        self,
        cursor: str | None = None,
    ) -> tuple[list[Change], str | None]:
        """Get changes since cursor using the change log.

        Args:
            cursor: Change log cursor from previous call.

        Returns:
            Tuple of (changes, next_cursor).
        """
        params: dict[str, Any] = {"limit": self.config.page_size}
        if cursor:
            params["cursor"] = cursor

        response = self._request("GET", "/changes", params)

        changes = []
        for change_data in response["data"]:
            change_type = ChangeType(change_data.get("type", "updated"))

            # For non-delete changes, fetch the document
            doc = None
            if change_type != ChangeType.DELETED:
                doc = self.get_document(change_data["file_id"])

            changes.append(Change(
                document_id=change_data["file_id"],
                change_type=change_type,
                timestamp=datetime.fromisoformat(change_data["timestamp"]),
                document=doc,
            ))

        next_cursor = response.get("next_cursor")
        return changes, next_cursor

    def sync_all(
        self,
        checkpoint: SyncCheckpoint | None = None,
        state: SyncState | None = None,
    ) -> Iterator[Change]:
        """Sync all files and yield changes.

        Uses the change log for incremental sync when a checkpoint exists,
        otherwise does a full sync comparing against stored state.

        Args:
            checkpoint: Resume from this checkpoint.
            state: Known document state for change detection.

        Yields:
            Change objects for each modification.
        """
        state = state or SyncState()

        # If we have a checkpoint with a cursor, use the change log
        if checkpoint and checkpoint.cursor:
            cursor = checkpoint.cursor
            while True:
                changes, next_cursor = self.get_changes(cursor)
                for change in changes:
                    # Update state based on change
                    if change.change_type == ChangeType.DELETED:
                        state.remove_document(change.document_id)
                    elif change.document:
                        state.update_document(change.document)
                    yield change

                if not next_cursor:
                    break
                cursor = next_cursor
        else:
            # Full sync
            cursor = None
            seen_ids: set[str] = set()

            while True:
                docs, next_cursor = self.list_documents(cursor=cursor)

                for doc in docs:
                    # Fetch full content
                    full_doc = self.get_document(doc.id)
                    if not full_doc:
                        continue

                    seen_ids.add(full_doc.id)

                    old_hash = state.document_hash(full_doc.id)
                    if old_hash is None:
                        yield Change(
                            document_id=full_doc.id,
                            change_type=ChangeType.CREATED,
                            timestamp=full_doc.created_at,
                            document=full_doc,
                        )
                        state.update_document(full_doc)
                    elif old_hash != full_doc.content_hash:
                        yield Change(
                            document_id=full_doc.id,
                            change_type=ChangeType.UPDATED,
                            timestamp=full_doc.updated_at,
                            document=full_doc,
                            previous_content_hash=old_hash,
                        )
                        state.update_document(full_doc)
                    else:
                        # Check permission changes
                        perm_str = json.dumps([p.to_dict() for p in full_doc.permissions], sort_keys=True)
                        new_perm_hash = hashlib.sha256(perm_str.encode()).hexdigest()
                        old_perm_hash = state.permission_hash(full_doc.id)

                        if old_perm_hash and old_perm_hash != new_perm_hash:
                            yield Change(
                                document_id=full_doc.id,
                                change_type=ChangeType.PERMISSION_CHANGED,
                                timestamp=full_doc.updated_at,
                                document=full_doc,
                            )
                            state.update_document(full_doc)

                if not next_cursor:
                    break
                cursor = next_cursor

            # Check for deleted files
            for doc_id in list(state.documents.keys()):
                if doc_id not in seen_ids:
                    yield Change(
                        document_id=doc_id,
                        change_type=ChangeType.DELETED,
                        timestamp=datetime.now(),
                    )
                    state.remove_document(doc_id)

    def close(self) -> None:
        """Close the HTTP client."""
        self._client.close()

    def __enter__(self) -> DriveConnector:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
