# Exercises: Connectors & Sync

## Exercise 1: Retry with Jitter (★★☆☆)

The current backoff implementation uses fixed exponential delays (1s, 2s, 4s...). This can cause "thundering herd" problems when many clients retry at the same time.

Implement a `retry_with_jitter` function that adds random variation to the delay:

```python
def retry_with_jitter(
    func: Callable,
    max_retries: int = 3,
    base_delay: float = 1.0,
    jitter_factor: float = 0.5,
) -> Any:
    """
    Retry a function with exponential backoff and jitter.

    jitter_factor=0.5 means +/- 50% random variation.
    """
```

**Questions:**
1. Why does synchronized retry cause problems?
2. How does jitter help?
3. What jitter_factor would you use in production?

---

## Exercise 2: Detect Renames (★★★☆)

A document might be renamed without its content changing. Currently, this would appear as a delete followed by a create with a different ID.

Design a system to detect renames:

```python
def detect_renames(
    changes: list[Change],
    threshold: float = 0.9,
) -> list[tuple[str, str]]:
    """
    Identify delete+create pairs that are likely renames.

    Returns list of (old_id, new_id) pairs.
    """
```

**Considerations:**
1. What signals indicate a rename vs. a true delete+create?
2. How do you handle partial content changes with rename?
3. What's the performance impact of checking all delete+create pairs?

---

## Exercise 3: Optimize Cold Start (★★★☆)

On first sync, there's no state—you must fetch everything. For a wiki with 10,000 pages, this means 10,000 individual API calls to get content.

Design optimizations for cold start:

1. **Batch fetching**: If the API supports it, fetch multiple documents per request
2. **Parallel fetching**: Fetch multiple pages concurrently (respecting rate limits)
3. **Prioritization**: Sync recently updated documents first

**Deliverables:**
1. Pseudo-code for each optimization
2. Rate limit handling strategy for parallel fetching
3. Trade-off analysis (when to use each optimization)

---

## Exercise 4: Unified Entity View (★★★★)

The same person might have:
- Wiki pages they authored
- Drive files they own
- Tickets they submitted

Design a system to link these for a unified view:

```python
@dataclass
class UnifiedEntity:
    entity_id: str  # e.g., "user:jane@example.com"
    documents: list[Document]
    total_documents: int
    primary_source: str  # Most authoritative source

def build_entity_index(
    documents: list[Document],
) -> dict[str, UnifiedEntity]:
    """
    Build an index of entities to their associated documents.
    """
```

**Questions:**
1. How do you identify the same person across sources? (email, name, ID)
2. How do you handle inconsistent identifiers? (jane@ vs Jane Smith)
3. What metadata should the unified view expose?
4. How does this interact with permissions?
