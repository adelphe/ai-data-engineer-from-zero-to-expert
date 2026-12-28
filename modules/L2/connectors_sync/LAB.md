# Lab 2.2: Multi-Source Sync

Build a sync system that pulls documents from NorthPeak's wiki, drive, and tickets APIs, tracking changes and permissions.

## Context

NorthPeak has three document sources for their RAG system:
1. **Wiki** (port 9001): Internal documentation
2. **Drive** (port 9003): Shared files
3. **Tickets** (port 9005): Support tickets

Your job is to build a sync system that:
- Pulls documents incrementally (only what changed)
- Tracks permissions alongside content
- Detects cross-source duplicates
- Handles deletions and permission changes

## Setup

```bash
# Start the fake APIs
make fakes-up

# Generate test data
python -m lab.generate_data
```

## Tasks

### Task 1: Implement Wiki Sync (20 points)

Create a sync function that pulls all wiki pages:

```python
def sync_wiki(
    config: ConnectorConfig,
    state_dir: Path,
) -> SyncResult:
    """
    Sync wiki pages with change detection.

    Returns a SyncResult with counts of created, updated, deleted documents.
    """
```

Requirements:
- Handle pagination correctly
- Track document hashes for change detection
- Save checkpoint after successful sync
- Detect deletes by comparing against stored state

### Task 2: Implement Drive Sync (20 points)

Create a sync function for drive files:

```python
def sync_drive(
    config: ConnectorConfig,
    state_dir: Path,
) -> SyncResult:
    """
    Sync drive files with content and permission tracking.
    """
```

Requirements:
- Fetch file content (not just metadata)
- Track permissions alongside content
- Use the change log API when available

### Task 3: Implement Tickets Sync (15 points)

Create a sync function for tickets:

```python
def sync_tickets(
    config: ConnectorConfig,
    state_dir: Path,
    updated_since: datetime | None = None,
) -> SyncResult:
    """
    Sync support tickets with incremental updates.
    """
```

Requirements:
- Support incremental sync via updated_since
- Include conversation history in document content
- Track ticket status and priority in metadata

### Task 4: Permission Change Detection (15 points)

Implement permission change tracking:

```python
def detect_permission_changes(
    current_docs: list[Document],
    state: SyncState,
) -> list[Change]:
    """
    Detect documents where permissions changed but content didn't.
    """
```

Requirements:
- Hash permissions separately from content
- Emit PERMISSION_CHANGED change type
- Include old and new permission hashes

### Task 5: Cross-Source Deduplication (15 points)

Implement duplicate detection:

```python
def find_duplicates(
    documents: list[Document],
) -> list[DuplicateGroup]:
    """
    Find documents with identical content across sources.

    Returns groups of (source, doc_id) pairs with matching content.
    """
```

Requirements:
- Group by content hash
- Handle documents from different sources
- Return which document to keep as canonical

### Task 6: Full Multi-Source Sync (15 points)

Orchestrate sync across all sources:

```python
def sync_all_sources(
    state_dir: Path,
) -> dict[str, SyncResult]:
    """
    Sync all sources and return aggregated results.
    """
```

Requirements:
- Sync wiki, drive, and tickets
- Aggregate results
- Run deduplication after sync

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Wiki sync handles pagination | `test_wiki_pagination` | 5 |
| Wiki sync detects new documents | `test_wiki_creates` | 5 |
| Wiki sync detects updates | `test_wiki_updates` | 5 |
| Wiki sync detects deletes | `test_wiki_deletes` | 5 |
| Drive sync fetches content | `test_drive_content` | 5 |
| Drive sync tracks permissions | `test_drive_permissions` | 10 |
| Drive sync uses change log | `test_drive_changes` | 5 |
| Tickets sync is incremental | `test_tickets_incremental` | 10 |
| Tickets sync includes messages | `test_tickets_messages` | 5 |
| Permission changes detected | `test_permission_changes` | 15 |
| Duplicates found across sources | `test_cross_source_dedup` | 15 |
| Full sync orchestration | `test_sync_all` | 15 |
| **Total** | | **100** |

## How to Run

```bash
# Start fake APIs
make fakes-up

# Run your solution
python -m lab.multi_source_sync

# Grade your work
pytest lab/tests/ -v
```

## Common Errors

| Error | Meaning | Fix |
|-------|---------|-----|
| `Connection refused` | Fake APIs not running | Run `make fakes-up` |
| `401 Unauthorized` | Invalid token | Use "service" or "admin" token |
| `429 Too Many Requests` | Rate limited | Implement backoff |
| `Checkpoint not found` | First run | Expected on first sync |

## Stretch Goals (Ungraded)

1. **Parallel sync**: Sync all sources concurrently (respecting rate limits)
2. **Conflict resolution**: Handle case where same content exists in wiki and drive with different permissions
3. **Webhook simulation**: Implement push-based notification handling
4. **Partial failure recovery**: Resume from exact document where failure occurred
