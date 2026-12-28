"""Solution for Lab 2.2: Multi-Source Sync.

This module implements a multi-source sync system that:
- Syncs documents from wiki, drive, and tickets
- Detects creates, updates, deletes, and permission changes
- Handles cross-source deduplication
"""

import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from aide.connectors import (
    Change,
    ChangeType,
    Document,
    Permission,
    SyncResult,
    SyncState,
)

# =============================================================================
# Task 1: Wiki Sync
# =============================================================================


def sync_wiki_pages(
    pages_data: list[dict[str, Any]],
    page_size: int = 100,  # noqa: ARG001
) -> list[Document]:
    """Process paginated wiki page data into Documents.

    Args:
        pages_data: List of raw page data from API.
        page_size: Expected page size for pagination.

    Returns:
        List of Document objects.
    """
    documents = []

    for page in pages_data:
        # Parse permissions
        perm_data = page.get("permissions", {})
        permissions = []

        if isinstance(perm_data, dict):
            level = perm_data.get("level", "internal")
            if level == "public":
                permissions.append(Permission(principal="public", level="read"))
            elif level in ("internal", "restricted"):
                permissions.append(Permission(principal="authenticated", level="read"))
        elif isinstance(perm_data, list):
            for p in perm_data:
                if isinstance(p, dict):
                    permissions.append(Permission(
                        principal=p.get("principal", "unknown"),
                        level=p.get("level", "read"),
                    ))

        # Handle content that might be a list
        content = page.get("content", "")
        if isinstance(content, list):
            content = "\n\n".join(content)

        doc = Document(
            id=page["id"],
            source="wiki",
            title=page.get("title", ""),
            content=content,
            content_type="text/plain",
            permissions=permissions,
            created_at=datetime.fromisoformat(page["created_at"]),
            updated_at=datetime.fromisoformat(page["updated_at"]),
        )
        documents.append(doc)

    return documents


def detect_changes(
    current_docs: list[Document],
    state: SyncState,
) -> list[Change]:
    """Detect created and updated documents.

    Args:
        current_docs: Documents from current sync.
        state: Previous sync state.

    Returns:
        List of Change objects for creates and updates.
    """
    changes = []

    for doc in current_docs:
        old_hash = state.document_hash(doc.id)

        if old_hash is None:
            # New document
            changes.append(Change(
                document_id=doc.id,
                change_type=ChangeType.CREATED,
                timestamp=doc.created_at,
                document=doc,
            ))
        elif old_hash != doc.content_hash:
            # Updated document
            changes.append(Change(
                document_id=doc.id,
                change_type=ChangeType.UPDATED,
                timestamp=doc.updated_at,
                document=doc,
                previous_content_hash=old_hash,
            ))

    return changes


def detect_deletes(
    current_ids: set[str],
    state: SyncState,
) -> list[Change]:
    """Detect deleted documents.

    Args:
        current_ids: Set of document IDs in current sync.
        state: Previous sync state (has all known document IDs).

    Returns:
        List of Change objects for deletes.
    """
    changes = []

    # Find documents in state but not in current
    for doc_id in state.documents:
        if doc_id not in current_ids:
            changes.append(Change(
                document_id=doc_id,
                change_type=ChangeType.DELETED,
                timestamp=datetime.now(),
            ))

    return changes


# =============================================================================
# Task 2: Drive Sync
# =============================================================================


def process_drive_file(
    file_meta: dict[str, Any],
    content: str,
) -> Document:
    """Process drive file metadata and content into a Document.

    Args:
        file_meta: File metadata from API.
        content: File content.

    Returns:
        Document with content and permissions.
    """
    permissions = []

    # Owner gets admin level
    owner = file_meta.get("owner")
    if owner:
        permissions.append(Permission(principal=owner, level="admin"))

    # Parse permission levels
    perm_list = file_meta.get("permissions", [])
    if isinstance(perm_list, list):
        for perm in perm_list:
            if isinstance(perm, str):
                permissions.append(Permission(principal="authenticated", level=perm))
            elif isinstance(perm, dict):
                permissions.append(Permission(
                    principal=perm.get("principal", "unknown"),
                    level=perm.get("level", "read"),
                ))

    return Document(
        id=file_meta["id"],
        source="drive",
        title=file_meta.get("name", ""),
        content=content,
        content_type=file_meta.get("mime_type", "application/octet-stream"),
        permissions=permissions,
        created_at=datetime.fromisoformat(file_meta["created_at"]),
        updated_at=datetime.fromisoformat(file_meta["updated_at"]),
    )


def process_change_log(
    changes_data: list[dict[str, Any]],
) -> list[Change]:
    """Process change log entries from drive API.

    Args:
        changes_data: List of change entries from /changes API.

    Returns:
        List of Change objects.
    """
    type_mapping = {
        "created": ChangeType.CREATED,
        "updated": ChangeType.UPDATED,
        "deleted": ChangeType.DELETED,
        "permission_changed": ChangeType.PERMISSION_CHANGED,
    }

    changes = []

    for entry in changes_data:
        change_type_str = entry.get("type", "updated")
        change_type = type_mapping.get(change_type_str, ChangeType.UPDATED)

        changes.append(Change(
            document_id=entry["file_id"],
            change_type=change_type,
            timestamp=datetime.fromisoformat(entry["timestamp"]),
        ))

    return changes


# =============================================================================
# Task 3: Tickets Sync
# =============================================================================


def filter_tickets_by_date(
    tickets: list[dict[str, Any]],
    since: datetime,
) -> list[dict[str, Any]]:
    """Filter tickets updated after a given date.

    Args:
        tickets: All tickets from API.
        since: Only return tickets updated after this time.

    Returns:
        Filtered list of tickets.
    """
    filtered = []

    for ticket in tickets:
        updated_at = datetime.fromisoformat(ticket["updated_at"])
        if updated_at >= since:
            filtered.append(ticket)

    return filtered


def process_ticket(
    ticket: dict[str, Any],
) -> Document:
    """Process a ticket into a Document with messages.

    Args:
        ticket: Ticket data with optional 'messages' field.

    Returns:
        Document with ticket content and messages.
    """
    # Build content from subject, body, and messages
    content_parts = [
        f"Subject: {ticket.get('subject', '')}",
        f"Status: {ticket.get('status', '')}",
        f"Priority: {ticket.get('priority', '')}",
        "",
        ticket.get("body", ""),
    ]

    # Add conversation history
    messages = ticket.get("messages", [])
    if messages:
        content_parts.append("\n--- Conversation ---")
        for msg in messages:
            role = msg.get("role", "unknown")
            content = msg.get("content", "")
            timestamp = msg.get("timestamp", "")
            content_parts.append(f"\n[{timestamp}] {role}: {content}")

    # Build permissions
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
        source="tickets",
        title=ticket.get("subject", ""),
        content="\n".join(content_parts),
        content_type="text/plain",
        permissions=permissions,
        created_at=datetime.fromisoformat(ticket["created_at"]),
        updated_at=datetime.fromisoformat(ticket["updated_at"]),
        metadata={
            "customer_id": customer_id,
            "status": ticket.get("status"),
            "priority": ticket.get("priority"),
        },
    )


# =============================================================================
# Task 4: Permission Change Detection
# =============================================================================


def detect_permission_changes(
    current_docs: list[Document],
    state: SyncState,
) -> list[Change]:
    """Detect documents where permissions changed but content didn't.

    Args:
        current_docs: Documents from current sync.
        state: Previous sync state.

    Returns:
        List of PERMISSION_CHANGED changes.
    """
    changes = []

    for doc in current_docs:
        old_content_hash = state.document_hash(doc.id)

        # Only check documents we already know about
        if old_content_hash is None:
            continue

        # Only check if content is unchanged
        if old_content_hash != doc.content_hash:
            continue

        # Compute current permission hash
        perm_str = json.dumps(
            [p.to_dict() for p in doc.permissions],
            sort_keys=True,
        )
        new_perm_hash = hashlib.sha256(perm_str.encode()).hexdigest()

        # Get previous permission hash
        old_perm_hash = state.permission_hash(doc.id)

        # Check if permissions changed
        if old_perm_hash and old_perm_hash != new_perm_hash:
            changes.append(Change(
                document_id=doc.id,
                change_type=ChangeType.PERMISSION_CHANGED,
                timestamp=doc.updated_at,
                document=doc,
            ))

    return changes


# =============================================================================
# Task 5: Cross-Source Deduplication
# =============================================================================


class DuplicateGroup:
    """Group of duplicate documents."""

    def __init__(self, content_hash: str):
        self.content_hash = content_hash
        self.documents: list[tuple[str, str]] = []  # (source, doc_id)

    def add(self, source: str, doc_id: str) -> None:
        self.documents.append((source, doc_id))


def find_duplicates(
    documents: list[Document],
    min_copies: int = 2,
) -> list[DuplicateGroup]:
    """Find documents with identical content across sources.

    Args:
        documents: All documents from all sources.
        min_copies: Minimum number of copies to be considered duplicate.

    Returns:
        List of DuplicateGroup with matching documents.
    """
    # Group by content hash
    by_hash: dict[str, list[tuple[str, str]]] = {}

    for doc in documents:
        if doc.content_hash not in by_hash:
            by_hash[doc.content_hash] = []
        by_hash[doc.content_hash].append((doc.source, doc.id))

    # Find duplicates
    duplicates = []

    for content_hash, locations in by_hash.items():
        if len(locations) >= min_copies:
            group = DuplicateGroup(content_hash)
            for source, doc_id in locations:
                group.add(source, doc_id)
            duplicates.append(group)

    return duplicates


# =============================================================================
# Task 6: Full Multi-Source Sync
# =============================================================================


def sync_all_sources(
    state_dir: Path,
    use_mock_data: bool = False,
) -> dict[str, SyncResult]:
    """Sync all sources and return aggregated results.

    Args:
        state_dir: Directory for sync state.
        use_mock_data: Use mock data instead of real APIs (for testing).

    Returns:
        Dictionary of source name to SyncResult.
    """
    state_dir = Path(state_dir)
    state_dir.mkdir(parents=True, exist_ok=True)
    results = {}

    if use_mock_data:
        # Generate mock data for testing - try multiple import paths
        try:
            from lab.generate_data import generate_mock_data
        except ModuleNotFoundError:
            # When running from module lab directory
            import pathlib
            import sys
            # Add module lab to path
            module_lab = pathlib.Path(__file__).parent.parent.parent.parent / "modules" / "L2" / "connectors_sync" / "lab"
            if str(module_lab) not in sys.path:
                sys.path.insert(0, str(module_lab))
            from generate_data import generate_mock_data
        mock_data = generate_mock_data()

        # Sync wiki
        wiki_started = datetime.now()
        wiki_state_dir = state_dir / "wiki"
        wiki_state_dir.mkdir(exist_ok=True)
        wiki_state = SyncState.load(wiki_state_dir / "state.json")

        wiki_docs = sync_wiki_pages(mock_data["wiki"])
        wiki_changes = detect_changes(wiki_docs, wiki_state)

        for doc in wiki_docs:
            wiki_state.update_document(doc)
        wiki_state.save(wiki_state_dir / "state.json")

        results["wiki"] = SyncResult(
            source="wiki",
            started_at=wiki_started,
            completed_at=datetime.now(),
            documents_fetched=len(wiki_docs),
            documents_created=len([c for c in wiki_changes if c.change_type == ChangeType.CREATED]),
            documents_updated=len([c for c in wiki_changes if c.change_type == ChangeType.UPDATED]),
            documents_deleted=0,
        )

        # Sync drive
        drive_started = datetime.now()
        drive_state_dir = state_dir / "drive"
        drive_state_dir.mkdir(exist_ok=True)
        drive_state = SyncState.load(drive_state_dir / "state.json")

        drive_docs = []
        for file_data in mock_data["drive"]:
            doc = process_drive_file(file_data, file_data.get("content", ""))
            drive_docs.append(doc)

        drive_changes = detect_changes(drive_docs, drive_state)

        for doc in drive_docs:
            drive_state.update_document(doc)
        drive_state.save(drive_state_dir / "state.json")

        results["drive"] = SyncResult(
            source="drive",
            started_at=drive_started,
            completed_at=datetime.now(),
            documents_fetched=len(drive_docs),
            documents_created=len([c for c in drive_changes if c.change_type == ChangeType.CREATED]),
            documents_updated=len([c for c in drive_changes if c.change_type == ChangeType.UPDATED]),
            documents_deleted=0,
        )

        # Sync tickets
        tickets_started = datetime.now()
        tickets_state_dir = state_dir / "tickets"
        tickets_state_dir.mkdir(exist_ok=True)
        tickets_state = SyncState.load(tickets_state_dir / "state.json")

        ticket_docs = [process_ticket(t) for t in mock_data["tickets"]]
        ticket_changes = detect_changes(ticket_docs, tickets_state)

        for doc in ticket_docs:
            tickets_state.update_document(doc)
        tickets_state.save(tickets_state_dir / "state.json")

        results["tickets"] = SyncResult(
            source="tickets",
            started_at=tickets_started,
            completed_at=datetime.now(),
            documents_fetched=len(ticket_docs),
            documents_created=len([c for c in ticket_changes if c.change_type == ChangeType.CREATED]),
            documents_updated=len([c for c in ticket_changes if c.change_type == ChangeType.UPDATED]),
            documents_deleted=0,
        )

    else:
        # Real API sync would go here
        pass

    return results


if __name__ == "__main__":
    import tempfile
    from pathlib import Path

    print("Multi-Source Sync - Solution")
    print("=" * 40)

    with tempfile.TemporaryDirectory() as tmpdir:
        results = sync_all_sources(Path(tmpdir), use_mock_data=True)

        for source, result in results.items():
            print(f"\n{source}:")
            print(f"  Fetched: {result.documents_fetched}")
            print(f"  Created: {result.documents_created}")
            print(f"  Updated: {result.documents_updated}")
