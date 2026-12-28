# 2.2 — Connectors & Sync

**Level:** L2 Intermediate | **Type:** Build | **Time:** 6–8 hours | **Prereqs:** 2.1 | **Competencies:** C01, C21 | **Foundations:** F1, F4, F5

## Learning Objectives

By the end of this module, you will be able to:

1. **Build** connectors that pull data from paginated APIs with rate limiting
2. **Implement** incremental sync using cursors and checkpoints
3. **Track** permissions alongside content (F4: Access Control)
4. **Handle** source-side changes: deletions, renames, and permission changes
5. **Detect** cross-source duplicates using content hashing

## The Problem

**The story:** NorthPeak's document search was built by fetching all documents every night. At first this worked fine—200 wiki pages, 50 drive files, 1,000 tickets. But as the company grew to 10,000 wiki pages and 50,000 tickets, the nightly sync:

1. Took 4 hours instead of 20 minutes
2. Hit API rate limits, causing partial failures
3. Re-indexed unchanged documents, wasting embedding API costs
4. Failed to notice when HR documents' permissions changed (exposing sensitive data)
5. Kept deleted documents in search results for days

After a security audit flagged that terminated employee records were still searchable, they had to rebuild the entire sync system.

**The cost:**
- €8,000/month in unnecessary embedding API calls
- Security incident (potential GDPR violation)
- 2 weeks engineering time for emergency rewrite
- Loss of trust from HR and legal teams

## The Concept

### Incremental Sync Architecture

Instead of fetching everything every time, track what changed:

```mermaid
flowchart LR
    subgraph Sources["External Sources"]
        Wiki[Wiki API]
        Drive[Drive API]
        Tickets[Tickets API]
    end

    subgraph Connectors["Connectors"]
        WC[Wiki Connector]
        DC[Drive Connector]
        TC[Tickets Connector]
    end

    subgraph Sync["Sync Manager"]
        CP[Checkpoints]
        ST[State Tracking]
        DD[Dedup Detection]
    end

    subgraph Output["Document Store"]
        Docs[(Documents)]
        Perms[(Permissions)]
    end

    Wiki --> WC
    Drive --> DC
    Tickets --> TC

    WC --> CP
    DC --> CP
    TC --> CP

    CP --> ST
    ST --> DD
    DD --> Docs
    DD --> Perms
```

### Key Components

**1. Cursor-Based Pagination**

APIs return pages of results with a cursor for the next page:

```python
# First request
response = api.get("/pages?limit=100")
# Returns: {"data": [...100 pages...], "next_cursor": "abc123", "has_more": true}

# Next request
response = api.get("/pages?limit=100&cursor=abc123")
# Returns: {"data": [...100 more...], "next_cursor": "def456", "has_more": true}
```

**2. Checkpoints for Resumability**

If sync fails, resume from where you left off:

```json
{
  "source": "wiki",
  "cursor": "abc123",
  "last_sync_at": "2024-01-15T10:30:00Z",
  "documents_synced": 1234
}
```

**3. Change Detection**

Compare document hashes to detect changes:

| Previous Hash | Current Hash | Action |
|---------------|--------------|--------|
| None | abc123 | CREATE |
| abc123 | abc123 | SKIP (unchanged) |
| abc123 | def456 | UPDATE |
| abc123 | (not in source) | DELETE |

**4. Permission Tracking (F4)**

Sync permissions alongside content—a document's access rules are part of its identity:

```python
@dataclass
class Document:
    id: str
    content: str
    permissions: list[Permission]  # WHO can access
    content_hash: str              # WHAT changed
    permission_hash: str           # ACCESS changed
```

### Rate Limiting and Backoff

APIs protect themselves with rate limits. Handle them gracefully:

```python
def request_with_backoff(url, max_retries=3):
    delay = 1.0

    for attempt in range(max_retries):
        response = requests.get(url)

        if response.status_code == 429:  # Rate limited
            retry_after = int(response.headers.get("Retry-After", delay))
            time.sleep(retry_after)
            delay *= 2  # Exponential backoff
            continue

        return response

    raise RateLimitExceeded()
```

## Build It

### Step 1: Create a Connector

The `WikiConnector` fetches pages with pagination and permissions:

```python
from aide.connectors import WikiConnector, ConnectorConfig

config = ConnectorConfig(
    base_url="http://localhost:9001",
    token="service",
    page_size=100,
    max_retries=3,
)

wiki = WikiConnector(config)

# List all pages
cursor = None
all_docs = []

while True:
    docs, next_cursor = wiki.list_documents(cursor=cursor)
    all_docs.extend(docs)

    if not next_cursor:
        break
    cursor = next_cursor

print(f"Fetched {len(all_docs)} wiki pages")

# Check a document's permissions
doc = wiki.get_document("WIKI-000001")
for perm in doc.permissions:
    print(f"{perm.principal}: {perm.level}")
```

### Step 2: Track State for Change Detection

The `SyncState` remembers what you've seen:

```python
from aide.connectors import SyncState
from pathlib import Path

# Load previous state (or start fresh)
state = SyncState.load(Path("sync_state/wiki/state.json"))

# During sync, compare hashes
for doc in fetched_docs:
    old_hash = state.document_hash(doc.id)

    if old_hash is None:
        print(f"NEW: {doc.id}")
    elif old_hash != doc.content_hash:
        print(f"UPDATED: {doc.id}")
    else:
        # Check if permissions changed
        if state.permission_hash(doc.id) != compute_perm_hash(doc):
            print(f"PERMISSION CHANGED: {doc.id}")

    state.update_document(doc)

# Save state for next sync
state.save(Path("sync_state/wiki/state.json"))
```

### Step 3: Incremental Sync with Checkpoints

The `IncrementalSync` class handles the full flow:

```python
from aide.connectors import IncrementalSync, WikiConnector
from pathlib import Path

connector = WikiConnector(config)
sync = IncrementalSync(
    connector=connector,
    state_dir=Path("sync_state/wiki"),
)

# This will:
# 1. Load checkpoint and state
# 2. Fetch only changed documents
# 3. Detect creates, updates, deletes
# 4. Save checkpoint for next run
result = sync.run(
    on_change=lambda change: print(f"{change.change_type}: {change.document_id}")
)

print(f"Created: {result.documents_created}")
print(f"Updated: {result.documents_updated}")
print(f"Deleted: {result.documents_deleted}")
```

### Step 4: Multi-Source Sync with Deduplication

The `SyncManager` orchestrates multiple connectors:

```python
from aide.connectors import (
    SyncManager,
    WikiConnector,
    DriveConnector,
    TicketsConnector,
    ConnectorConfig,
    InMemoryDocumentStore,
)
from pathlib import Path

# Configure connectors
wiki = WikiConnector(ConnectorConfig(base_url="http://localhost:9001", token="service"))
drive = DriveConnector(ConnectorConfig(base_url="http://localhost:9003", token="service"))
tickets = TicketsConnector(ConnectorConfig(base_url="http://localhost:9005", token="service"))

# Create sync manager
store = InMemoryDocumentStore()
manager = SyncManager(
    connectors={"wiki": wiki, "drive": drive, "tickets": tickets},
    state_dir=Path("sync_state"),
    document_store=store,
)

# Sync all sources
results = manager.sync_all()
for source, result in results.items():
    print(f"{source}: {result.documents_created} created, {result.documents_updated} updated")

# Find cross-source duplicates
duplicates = manager.find_duplicates()
for dup in duplicates:
    print(f"Duplicate content found in: {dup.documents}")
```

### Step 5: Handle Permission Changes

Detect when access rules change (critical for F4):

```python
def on_change(change):
    if change.change_type == ChangeType.PERMISSION_CHANGED:
        # This is a security-relevant change!
        doc = change.document
        print(f"⚠️ Permissions changed for {doc.id}")

        # Update your access control system
        for perm in doc.permissions:
            update_access_rule(doc.id, perm.principal, perm.level)

        # Maybe re-evaluate who can see this in search results
        reindex_document(doc)
```

## Use It

Run the multi-source sync on NorthPeak's fake APIs:

```bash
# Start the fake APIs
make fakes-up

# Run your sync
cd modules/L2/connectors_sync/lab
python -m solution.multi_source_sync

# Expected output:
# Starting multi-source sync...
#
# [wiki] Syncing...
# [wiki] ✓ 200 pages (45 new, 12 updated, 2 deleted)
#
# [drive] Syncing...
# [drive] ✓ 150 files (30 new, 8 updated, 0 deleted)
#
# [tickets] Syncing...
# [tickets] ✓ 1000 tickets (100 new, 50 updated, 0 deleted)
#
# Cross-source duplicates found: 3
#   - WIKI-000042 == FILE-abc123def456 (same policy doc)
#
# Permission changes detected: 5
#   - WIKI-000089: level changed public → restricted
```

## In Industry

Production sync systems use sophisticated tools:

**Airbyte/Fivetran (Managed ETL)**
```yaml
# airbyte-config.yaml
connections:
  - source: confluence
    destination: vector-db
    sync_mode: incremental
    cursor_field: updated_at
    primary_key: page_id
```

**LangChain/LlamaIndex Document Loaders**
```python
from langchain.document_loaders import ConfluenceLoader

# Built-in connectors with pagination
loader = ConfluenceLoader(
    url="https://company.atlassian.net",
    token=os.environ["CONFLUENCE_TOKEN"],
    space_key="DOCS",
)

# Loads with proper rate limiting
docs = loader.load()
```

**Singer Protocol (Open Source)**
```python
# Singer taps emit records in a standard format
{
    "type": "RECORD",
    "stream": "pages",
    "record": {"id": "123", "title": "...", "content": "..."},
    "time_extracted": "2024-01-15T10:30:00Z"
}
```

## Ship It

This module adds to `aide/connectors/`:

| File | Purpose | Used In |
|------|---------|---------|
| `base.py` | Base classes (Document, Permission, Change) | 2.2, 2.3, G2 |
| `wiki.py` | Wiki connector | 2.2, G2 |
| `drive.py` | Drive connector | 2.2, G2 |
| `tickets.py` | Tickets connector | 2.2, G2 |
| `sync.py` | IncrementalSync, SyncManager | 2.2, 3.4, G2 |

## Failure Modes & Debugging

| Symptom | Likely Cause | Foundation Broken | Fix |
|---------|--------------|-------------------|-----|
| Sync takes hours | No incremental sync | F1 (Freshness) | Use cursors and updated_since |
| Deleted docs still appear | Not tracking deletes | F1 | Compare against full source |
| Wrong people see docs | Permissions not synced | F4 (Access Control) | Sync permissions with content |
| Same doc indexed twice | No cross-source dedup | F2 (Quality) | Hash content, deduplicate |
| Rate limit errors | No backoff | F1 | Exponential backoff with jitter |
| Partial sync lost | No checkpoints | F5 (Lineage) | Save checkpoint after each page |

### Debugging Tips

```python
# Check sync state
state = SyncState.load(Path("sync_state/wiki/state.json"))
print(f"Tracking {len(state.documents)} documents")

# Check checkpoint
checkpoint = SyncCheckpoint.load(Path("sync_state/wiki/checkpoint.json"))
print(f"Last sync: {checkpoint.last_sync_at}")
print(f"Cursor: {checkpoint.cursor}")

# Verify no permission drift
for doc in synced_docs:
    if doc.permissions != store.get(doc.id).permissions:
        print(f"⚠️ Permission mismatch: {doc.id}")
```

## Going Deeper

**Advanced patterns:**
- **CDC (Change Data Capture)**: For databases, capture the write-ahead log
- **Webhooks**: Push-based notification instead of polling
- **Conflict resolution**: When the same doc is edited in multiple sources

**Scale considerations:**
- Parallel sync across sources (but respect rate limits)
- Distributed state storage (Redis, PostgreSQL)
- Exactly-once processing with idempotent writes

## Lab

See [LAB.md](LAB.md) for the hands-on exercise.

**Commands:**
```bash
make fakes-up     # Start fake APIs
make lab M=2.2    # Run your solution
make grade M=2.2  # Grade your work
```

## Exercises

1. **Handle API failures**: The API sometimes returns 500 errors. Implement retry with exponential backoff and jitter.

2. **Detect renamed documents**: A document might be renamed without content change. How would you handle this?

3. **Optimize for cold start**: First sync has no state. How can you make it faster than fetching every document individually?

4. **Cross-source linking**: The same person might have wiki pages, drive files, and tickets. Design a system to link these for a unified view.

## Check Yourself

1. Why is cursor-based pagination preferred over offset-based for sync?

2. What happens if you don't track deletes and a document is removed from the source?

3. Why should permissions be synced alongside content rather than fetched separately?

4. What's the purpose of a checkpoint in incremental sync?

5. How does content hashing help with cross-source deduplication?

6. What should happen when a sync fails halfway through?

7. Why is exponential backoff used for rate limit handling?

8. What's the difference between polling and webhooks for change detection?

9. How would you handle a source that doesn't expose a change log API?

10. Why is permission change detection a security concern?

**Spaced Review (from L1):**

11. How does the idempotency principle from module 1.2 apply to document sync?

12. How might PII detection from module 1.3 integrate with document sync?

## Key Terms

| Term | What People Say | Precise Definition |
|------|-----------------|-------------------|
| Cursor | "Pagination token" | Opaque string returned by API indicating position in result set |
| Checkpoint | "Sync state" | Saved progress enabling resumable sync |
| CDC | "Change data capture" | Technique for detecting and capturing row-level changes in databases |
| Webhook | "Push notification" | HTTP callback sent by source when data changes |
| Rate limiting | "Throttling" | API restriction on request frequency to prevent abuse |

## Further Reading

- [Airbyte Documentation](https://docs.airbyte.com/) — Open-source data integration platform
- [Singer Protocol](https://www.singer.io/) — Standard for data extraction/loading
- [Google Drive API: Incremental Sync](https://developers.google.com/drive/api/guides/manage-changes) — Real-world change tracking API
- [Exponential Backoff](https://cloud.google.com/storage/docs/exponential-backoff) — Google's guide to retry strategies
- [LangChain Document Loaders](https://python.langchain.com/docs/modules/data_connection/document_loaders/) — Production-ready connectors
