"""Tickets connector for syncing support tickets.

This connector fetches support tickets with their conversation history,
supporting incremental sync based on updated_since filtering.

Introduced in Module 2.2 (Connectors & Sync).
"""

from __future__ import annotations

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


class TicketsConnector:
    """Connector for support tickets.

    Example:
        >>> config = ConnectorConfig(
        ...     base_url="http://localhost:9005",
        ...     token="service",
        ... )
        >>> tickets = TicketsConnector(config)
        >>> docs, cursor = tickets.list_documents()
        >>> for doc in docs:
        ...     print(f"{doc.id}: {doc.title}")
    """

    def __init__(self, config: ConnectorConfig) -> None:
        """Initialize the tickets connector.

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
        return "tickets"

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

    def _ticket_to_document(self, ticket: dict[str, Any]) -> Document:
        """Convert API ticket response to Document."""
        # Build content from ticket body and messages
        content_parts = [
            f"Subject: {ticket.get('subject', '')}",
            f"Status: {ticket.get('status', '')}",
            f"Priority: {ticket.get('priority', '')}",
            "",
            ticket.get("body", ""),
        ]

        # Add messages if present
        messages = ticket.get("messages", [])
        if messages:
            content_parts.append("\n--- Conversation ---")
            for msg in messages:
                role = msg.get("role", "unknown")
                content = msg.get("content", "")
                timestamp = msg.get("timestamp", "")
                content_parts.append(f"\n[{timestamp}] {role}: {content}")

        content = "\n".join(content_parts)

        # Tickets are internal by default
        permissions = [
            Permission(principal="authenticated", level="read"),
            Permission(principal="support_team", level="write"),
        ]

        # Customer can read their own ticket
        customer_id = ticket.get("customer_id")
        if customer_id:
            permissions.append(Permission(principal=customer_id, level="read"))

        return Document(
            id=ticket["id"],
            source=self.source_name,
            title=ticket.get("subject", ""),
            content=content,
            content_type="text/plain",
            permissions=permissions,
            created_at=datetime.fromisoformat(ticket["created_at"]),
            updated_at=datetime.fromisoformat(ticket["updated_at"]),
            metadata={
                "customer_id": customer_id,
                "status": ticket.get("status"),
                "priority": ticket.get("priority"),
                "labels": ticket.get("labels", []),
            },
        )

    def list_documents(
        self,
        cursor: str | None = None,
        updated_since: datetime | None = None,
        status: str | None = None,
    ) -> tuple[list[Document], str | None]:
        """List tickets with pagination.

        Args:
            cursor: Pagination cursor from previous call.
            updated_since: Only return tickets updated after this time.
            status: Filter by status (open, in_progress, resolved, closed).

        Returns:
            Tuple of (documents, next_cursor).
        """
        params: dict[str, Any] = {"limit": self.config.page_size}
        if cursor:
            params["cursor"] = cursor
        if updated_since:
            params["updated_since"] = updated_since.isoformat()
        if status:
            params["status"] = status

        response = self._request("GET", "/tickets", params)

        documents = [self._ticket_to_document(t) for t in response["data"]]
        next_cursor = response.get("next_cursor")

        return documents, next_cursor

    def get_document(self, doc_id: str) -> Document | None:
        """Get a single ticket by ID with messages.

        Args:
            doc_id: Ticket ID.

        Returns:
            Document or None if not found.
        """
        try:
            ticket = self._request("GET", f"/tickets/{doc_id}")
            return self._ticket_to_document(ticket)

        except httpx.HTTPStatusError as e:
            if e.response.status_code == 404:
                return None
            raise

    def get_changes(
        self,
        cursor: str | None = None,  # noqa: ARG002
    ) -> tuple[list[Change], str | None]:
        """Get changes since cursor.

        Tickets API doesn't expose a change log, so we detect changes
        by using updated_since filtering.

        Args:
            cursor: Not used directly (use sync_all with checkpoint).

        Returns:
            Empty list (use sync_all for change detection).
        """
        return [], None

    def sync_all(
        self,
        checkpoint: SyncCheckpoint | None = None,
        state: SyncState | None = None,
    ) -> Iterator[Change]:
        """Sync all tickets and yield changes.

        Uses updated_since filtering for incremental sync when a checkpoint
        exists, otherwise does a full sync.

        Args:
            checkpoint: Resume from this checkpoint.
            state: Known document state for change detection.

        Yields:
            Change objects for each modification.
        """
        state = state or SyncState()
        updated_since = checkpoint.last_sync_at if checkpoint else None
        cursor = None
        seen_ids: set[str] = set()

        while True:
            docs, next_cursor = self.list_documents(
                cursor=cursor,
                updated_since=updated_since,
            )

            for doc in docs:
                seen_ids.add(doc.id)

                # For incremental sync, all returned documents are either new or updated
                old_hash = state.document_hash(doc.id)

                if old_hash is None:
                    yield Change(
                        document_id=doc.id,
                        change_type=ChangeType.CREATED,
                        timestamp=doc.created_at,
                        document=doc,
                    )
                    state.update_document(doc)
                elif old_hash != doc.content_hash:
                    yield Change(
                        document_id=doc.id,
                        change_type=ChangeType.UPDATED,
                        timestamp=doc.updated_at,
                        document=doc,
                        previous_content_hash=old_hash,
                    )
                    state.update_document(doc)

            if not next_cursor:
                break
            cursor = next_cursor

        # Only check for deletes on full sync (no checkpoint)
        if not checkpoint:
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

    def __enter__(self) -> TicketsConnector:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()
