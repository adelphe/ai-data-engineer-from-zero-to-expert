"""Tests for Lab 2.2: Multi-Source Sync.

These tests verify:
- Pagination handling
- Change detection (creates, updates, deletes)
- Permission tracking
- Cross-source deduplication
"""

from datetime import datetime
from pathlib import Path

import pytest

from aide.connectors import (
    ChangeType,
    Document,
    Permission,
    SyncState,
)

# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture
def sample_documents() -> list[Document]:
    """Sample documents for testing."""
    return [
        Document(
            id="DOC-001",
            source="wiki",
            title="Getting Started",
            content="Welcome to NorthPeak!",
            content_type="text/plain",
            permissions=[Permission(principal="public", level="read")],
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 15),
        ),
        Document(
            id="DOC-002",
            source="wiki",
            title="Security Policy",
            content="Confidential security guidelines.",
            content_type="text/plain",
            permissions=[Permission(principal="security_team", level="read")],
            created_at=datetime(2024, 1, 5),
            updated_at=datetime(2024, 1, 20),
        ),
        Document(
            id="FILE-001",
            source="drive",
            title="Q1 Report",
            content="Quarterly report content.",
            content_type="application/pdf",
            permissions=[Permission(principal="management", level="read")],
            created_at=datetime(2024, 1, 10),
            updated_at=datetime(2024, 1, 10),
        ),
    ]


@pytest.fixture
def sync_state_with_docs(sample_documents: list[Document], tmp_path: Path) -> SyncState:
    """Create a sync state with existing documents."""
    state = SyncState()
    for doc in sample_documents[:2]:  # Only wiki docs
        state.update_document(doc)
    state.save(tmp_path / "state.json")
    return state


# =============================================================================
# Wiki Sync Tests (20 points)
# =============================================================================


def test_wiki_pagination() -> None:
    """Test wiki sync handles pagination correctly (5 points)."""
    from lab.multi_source_sync import sync_wiki_pages

    # Create mock data simulating pagination
    all_pages = [
        {"id": f"WIKI-{i:06d}", "title": f"Page {i}", "content": f"Content {i}",
         "created_at": "2024-01-01T00:00:00", "updated_at": "2024-01-01T00:00:00",
         "permissions": {"level": "public"}}
        for i in range(250)
    ]

    # sync_wiki_pages should handle multiple pages
    docs = sync_wiki_pages(all_pages, page_size=100)
    assert len(docs) == 250


def test_wiki_creates(tmp_path: Path) -> None:  # noqa: ARG001
    """Test wiki sync detects new documents (5 points)."""
    from lab.multi_source_sync import detect_changes

    # Empty state
    state = SyncState()

    # New document
    new_doc = Document(
        id="WIKI-NEW",
        source="wiki",
        title="New Page",
        content="New content",
        content_type="text/plain",
        permissions=[],
        created_at=datetime.now(),
        updated_at=datetime.now(),
    )

    changes = detect_changes([new_doc], state)
    creates = [c for c in changes if c.change_type == ChangeType.CREATED]

    assert len(creates) == 1
    assert creates[0].document_id == "WIKI-NEW"


def test_wiki_updates(sample_documents: list[Document], tmp_path: Path) -> None:  # noqa: ARG001
    """Test wiki sync detects updated documents (5 points)."""
    from lab.multi_source_sync import detect_changes

    state = SyncState()
    old_doc = sample_documents[0]
    state.update_document(old_doc)

    # Same doc with updated content
    updated_doc = Document(
        id=old_doc.id,
        source=old_doc.source,
        title=old_doc.title,
        content="Updated content!",  # Changed
        content_type=old_doc.content_type,
        permissions=old_doc.permissions,
        created_at=old_doc.created_at,
        updated_at=datetime.now(),
    )

    changes = detect_changes([updated_doc], state)
    updates = [c for c in changes if c.change_type == ChangeType.UPDATED]

    assert len(updates) == 1
    assert updates[0].document_id == old_doc.id


def test_wiki_deletes(sample_documents: list[Document], tmp_path: Path) -> None:  # noqa: ARG001
    """Test wiki sync detects deleted documents (5 points)."""
    from lab.multi_source_sync import detect_deletes

    state = SyncState()
    for doc in sample_documents[:2]:
        state.update_document(doc)

    # Only one document remains in source
    current_ids = {sample_documents[0].id}

    deletes = detect_deletes(current_ids, state)

    assert len(deletes) == 1
    assert deletes[0].document_id == sample_documents[1].id
    assert deletes[0].change_type == ChangeType.DELETED


# =============================================================================
# Drive Sync Tests (20 points)
# =============================================================================


def test_drive_content() -> None:
    """Test drive sync fetches content (5 points)."""
    from lab.multi_source_sync import process_drive_file

    file_meta = {
        "id": "FILE-001",
        "name": "report.pdf",
        "mime_type": "application/pdf",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00",
        "owner": "user@example.com",
        "permissions": ["read"],
    }
    content = "File content here"

    doc = process_drive_file(file_meta, content)

    assert doc.id == "FILE-001"
    assert doc.content == "File content here"
    assert doc.content_type == "application/pdf"


def test_drive_permissions() -> None:
    """Test drive sync tracks permissions (10 points)."""
    from lab.multi_source_sync import process_drive_file

    file_meta = {
        "id": "FILE-001",
        "name": "secret.pdf",
        "mime_type": "application/pdf",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-01T00:00:00",
        "owner": "admin@example.com",
        "permissions": ["read", "write"],
    }

    doc = process_drive_file(file_meta, "content")

    # Should have owner and permission entries
    assert len(doc.permissions) >= 1
    owners = [p for p in doc.permissions if p.level == "admin"]
    assert len(owners) >= 1


def test_drive_changes() -> None:
    """Test drive sync uses change log (5 points)."""
    from lab.multi_source_sync import process_change_log

    changes_data = [
        {"type": "created", "file_id": "FILE-001", "timestamp": "2024-01-01T00:00:00"},
        {"type": "updated", "file_id": "FILE-002", "timestamp": "2024-01-02T00:00:00"},
        {"type": "deleted", "file_id": "FILE-003", "timestamp": "2024-01-03T00:00:00"},
    ]

    changes = process_change_log(changes_data)

    assert len(changes) == 3
    assert changes[0].change_type == ChangeType.CREATED
    assert changes[1].change_type == ChangeType.UPDATED
    assert changes[2].change_type == ChangeType.DELETED


# =============================================================================
# Tickets Sync Tests (15 points)
# =============================================================================


def test_tickets_incremental() -> None:
    """Test tickets sync supports incremental updates (10 points)."""
    from lab.multi_source_sync import filter_tickets_by_date

    all_tickets = [
        {"id": f"TKT-{i}", "updated_at": f"2024-01-{15+i:02d}T00:00:00"}
        for i in range(10)
    ]

    # Filter to tickets updated after Jan 20
    since = datetime(2024, 1, 20)
    filtered = filter_tickets_by_date(all_tickets, since)

    # Should get tickets updated Jan 21-24
    assert len(filtered) == 5


def test_tickets_messages() -> None:
    """Test tickets sync includes messages (5 points)."""
    from lab.multi_source_sync import process_ticket

    ticket = {
        "id": "TKT-001",
        "subject": "Order issue",
        "body": "My order didn't arrive",
        "status": "open",
        "priority": "high",
        "customer_id": "CUST-001",
        "created_at": "2024-01-01T00:00:00",
        "updated_at": "2024-01-02T00:00:00",
        "messages": [
            {"role": "customer", "content": "Help!", "timestamp": "2024-01-01T10:00:00"},
            {"role": "agent", "content": "Let me check.", "timestamp": "2024-01-01T10:30:00"},
        ],
    }

    doc = process_ticket(ticket)

    assert "Help!" in doc.content
    assert "Let me check." in doc.content


# =============================================================================
# Permission Change Tests (15 points)
# =============================================================================


def test_permission_changes() -> None:
    """Test permission change detection (15 points)."""
    from lab.multi_source_sync import detect_permission_changes

    state = SyncState()

    # Original document with public permissions
    old_doc = Document(
        id="DOC-001",
        source="wiki",
        title="Policy",
        content="Public policy",
        content_type="text/plain",
        permissions=[Permission(principal="public", level="read")],
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )
    state.update_document(old_doc)

    # Same content but restricted permissions
    new_doc = Document(
        id="DOC-001",
        source="wiki",
        title="Policy",
        content="Public policy",  # Same content
        content_type="text/plain",
        permissions=[Permission(principal="hr_team", level="read")],  # Changed!
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 15),
    )

    changes = detect_permission_changes([new_doc], state)

    assert len(changes) == 1
    assert changes[0].change_type == ChangeType.PERMISSION_CHANGED
    assert changes[0].document_id == "DOC-001"


# =============================================================================
# Cross-Source Dedup Tests (15 points)
# =============================================================================


def test_cross_source_dedup() -> None:
    """Test cross-source duplicate detection (15 points)."""
    from lab.multi_source_sync import find_duplicates

    # Same content in wiki and drive
    wiki_doc = Document(
        id="WIKI-001",
        source="wiki",
        title="Return Policy",
        content="30-day return policy...",
        content_type="text/plain",
        permissions=[],
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )

    drive_doc = Document(
        id="FILE-001",
        source="drive",
        title="Returns.txt",
        content="30-day return policy...",  # Same content!
        content_type="text/plain",
        permissions=[],
        created_at=datetime(2024, 1, 5),
        updated_at=datetime(2024, 1, 5),
    )

    unique_doc = Document(
        id="WIKI-002",
        source="wiki",
        title="Shipping",
        content="Different content",
        content_type="text/plain",
        permissions=[],
        created_at=datetime(2024, 1, 1),
        updated_at=datetime(2024, 1, 1),
    )

    duplicates = find_duplicates([wiki_doc, drive_doc, unique_doc])

    assert len(duplicates) == 1
    dup_ids = {(d[0], d[1]) for d in duplicates[0].documents}
    assert ("wiki", "WIKI-001") in dup_ids
    assert ("drive", "FILE-001") in dup_ids


# =============================================================================
# Full Sync Tests (15 points)
# =============================================================================


def test_sync_all(tmp_path: Path) -> None:
    """Test full sync orchestration (15 points)."""
    from lab.multi_source_sync import sync_all_sources

    # This test uses mock data instead of real APIs
    results = sync_all_sources(tmp_path, use_mock_data=True)

    assert "wiki" in results
    assert "drive" in results
    assert "tickets" in results

    # Each source should have synced something
    total = sum(r.documents_fetched for r in results.values())
    assert total > 0
