"""Wiki connector for syncing internal wiki pages.

This connector fetches wiki pages with their content and permissions,
supporting incremental sync and permission change tracking.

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


class WikiConnector:
    """Connector for wiki pages.

    Example:
        >>> config = ConnectorConfig(
        ...     base_url="http://localhost:9001",
        ...     token="service",
        ... )
        >>> wiki = WikiConnector(config)
        >>> docs, cursor = wiki.list_documents()
        >>> for doc in docs:
        ...     print(f"{doc.id}: {doc.title}")
    """

    def __init__(self, config: ConnectorConfig) -> None:
        """Initialize the wiki connector.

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
        return "wiki"

    def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make a request with retry logic.

        Args:
            method: HTTP method.
            path: API path.
            params: Query parameters.

        Returns:
            Response JSON.

        Raises:
            httpx.HTTPStatusError: If request fails after retries.
        """
        attempt = 0
        delay = self.config.retry_delay

        while attempt < self.config.max_retries:
            try:
                response = self._client.request(method, path, params=params)

                # Handle rate limiting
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

    def _page_to_document(self, page: dict[str, Any]) -> Document:
        """Convert API page response to Document."""
        # Parse permissions
        perm_data = page.get("permissions", {})
        permissions = []

        # Handle different permission formats
        if isinstance(perm_data, dict):
            level = perm_data.get("level", "internal")
            groups = perm_data.get("groups", [])

            # Level-based permissions
            if level == "public":
                permissions.append(Permission(principal="public", level="read"))
            elif level in ("internal", "restricted"):
                permissions.append(Permission(principal="authenticated", level="read"))

            # Group-based permissions
            for group in groups:
                permissions.append(Permission(principal=f"group:{group}", level="read", inherited=True))

        content = page.get("content", "")
        if isinstance(content, list):
            content = "\n\n".join(content)

        return Document(
            id=page["id"],
            source=self.source_name,
            title=page.get("title", ""),
            content=content,
            content_type="text/plain",
            permissions=permissions,
            created_at=datetime.fromisoformat(page["created_at"]),
            updated_at=datetime.fromisoformat(page["updated_at"]),
            metadata={
                "space": page.get("space"),
                "author": page.get("author"),
            },
        )

    def list_documents(
        self,
        cursor: str | None = None,
        updated_since: datetime | None = None,
    ) -> tuple[list[Document], str | None]:
        """List wiki pages with pagination.

        Args:
            cursor: Pagination cursor from previous call.
            updated_since: Only return pages updated after this time.

        Returns:
            Tuple of (documents, next_cursor).
        """
        params: dict[str, Any] = {"limit": self.config.page_size}
        if cursor:
            params["cursor"] = cursor
        if updated_since:
            params["updated_since"] = updated_since.isoformat()

        response = self._request("GET", "/pages", params)

        documents = [self._page_to_document(page) for page in response["data"]]
        next_cursor = response.get("next_cursor")

        return documents, next_cursor

    def get_document(self, doc_id: str) -> Document | None:
        """Get a single wiki page by ID.

        Args:
            doc_id: Page ID.

        Returns:
            Document or None if not found.
        """
        try:
            page = self._request("GET", f"/pages/{doc_id}")
            return self._page_to_document(page)
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise

    def get_changes(
        self,
        cursor: str | None = None,  # noqa: ARG002
    ) -> tuple[list[Change], str | None]:
        """Get changes since cursor.

        Wiki doesn't have a dedicated change log, so we track changes
        by comparing document hashes.

        Args:
            cursor: Not used for wiki (use sync_all instead).

        Returns:
            Empty list (use sync_all for change detection).
        """
        # Wiki API doesn't expose a change log, so changes are detected
        # during full sync by comparing hashes
        return [], None

    def sync_all(
        self,
        checkpoint: SyncCheckpoint | None = None,
        state: SyncState | None = None,
    ) -> Iterator[Change]:
        """Sync all pages and yield changes.

        Compares current pages against stored state to detect:
        - New pages (created)
        - Updated pages (content changed)
        - Deleted pages (no longer in source)
        - Permission changes

        Args:
            checkpoint: Resume from this checkpoint (uses cursor).
            state: Known document state for change detection.

        Yields:
            Change objects for each modification.
        """
        state = state or SyncState()
        cursor = checkpoint.cursor if checkpoint else None
        seen_ids: set[str] = set()

        # Fetch all pages
        while True:
            docs, next_cursor = self.list_documents(cursor=cursor)

            for doc in docs:
                seen_ids.add(doc.id)

                # Check for new document
                old_hash = state.document_hash(doc.id)
                if old_hash is None:
                    yield Change(
                        document_id=doc.id,
                        change_type=ChangeType.CREATED,
                        timestamp=doc.created_at,
                        document=doc,
                    )
                    state.update_document(doc)
                    continue

                # Check for content change
                if old_hash != doc.content_hash:
                    yield Change(
                        document_id=doc.id,
                        change_type=ChangeType.UPDATED,
                        timestamp=doc.updated_at,
                        document=doc,
                        previous_content_hash=old_hash,
                    )
                    state.update_document(doc)
                    continue

                # Check for permission change
                perm_str = json.dumps([p.to_dict() for p in doc.permissions], sort_keys=True)
                new_perm_hash = hashlib.sha256(perm_str.encode()).hexdigest()
                old_perm_hash = state.permission_hash(doc.id)

                if old_perm_hash and old_perm_hash != new_perm_hash:
                    yield Change(
                        document_id=doc.id,
                        change_type=ChangeType.PERMISSION_CHANGED,
                        timestamp=doc.updated_at,
                        document=doc,
                        permission_changes={"old_hash": old_perm_hash, "new_hash": new_perm_hash},
                    )
                    state.update_document(doc)

            if not next_cursor:
                break
            cursor = next_cursor

        # Check for deleted documents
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

    def __enter__(self) -> WikiConnector:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
