# Exercises — Module 1.5

## Exercise 1: Verify snapshot integrity

Write a function that verifies a snapshot's integrity by checking that all referenced objects exist in the store and have correct hashes.

```python
def verify_snapshot_integrity(store: ContentAddressedStore, snapshot_id: str) -> dict:
    """Verify that a snapshot can be restored.

    Returns:
        Dictionary with:
        - valid: True if all objects are present and correct
        - missing: List of missing file paths
        - corrupted: List of files with wrong hashes
    """
    # Hint: Use store.verify_snapshot() or implement manually
    pass
```

Test with:
```bash
# Corrupt an object file, then verify
echo "corrupted" > .aide-store/objects/ab/abcd1234...
python -c "verify_snapshot_integrity(store, snapshot_id)"
```

## Exercise 2: Garbage collection

Implement a function that finds and removes unreferenced objects from the store (objects not referenced by any snapshot).

```python
def garbage_collect(store: ContentAddressedStore, dry_run: bool = True) -> dict:
    """Remove unreferenced objects from the store.

    Args:
        store: Content-addressed store.
        dry_run: If True, only report what would be removed.

    Returns:
        Dictionary with:
        - removed_count: Number of objects (would be) removed
        - removed_bytes: Bytes (would be) freed
        - objects: List of removed object hashes
    """
    # Hint: Collect all hashes from all snapshots, then find objects not in that set
    pass
```

## Exercise 3: Iceberg compaction

Write a function that compacts small data files in an Iceberg table into larger ones. This is important for query performance.

```python
def compact_table(manager: IcebergTableManager, table_name: str, target_size_mb: int = 128) -> dict:
    """Compact small files into larger ones.

    Returns:
        Dictionary with:
        - files_before: Number of files before compaction
        - files_after: Number of files after
        - bytes_saved: Storage reduction from deduplication
    """
    # Note: Full compaction requires rewriting files
    # For this exercise, just count files and estimate
    pass
```

## Exercise 4: Time travel audit log

Create an audit log that tracks all time travel queries, recording who accessed what historical data and when. This is important for compliance.

```python
@dataclass
class AuditEntry:
    timestamp: datetime
    user: str
    table: str
    snapshot_id: int
    query_type: str  # "read", "read_as_of", "diff"

class AuditedTableManager:
    """Wrapper around IcebergTableManager that logs all access."""

    def __init__(self, manager: IcebergTableManager, audit_path: Path):
        self.manager = manager
        self.audit_path = audit_path

    def read_as_of(self, table_name: str, snapshot_id: int, user: str) -> pl.DataFrame:
        """Read historical data with audit logging."""
        # TODO: Log the access, then delegate to manager
        pass

    def get_audit_log(self, table_name: str = None) -> list[AuditEntry]:
        """Get audit log entries, optionally filtered by table."""
        pass
```

## Tips

- **Exercise 1**: The `store.verify_snapshot()` method does most of the work. For manual implementation, iterate over `snapshot.files` and check each object path.

- **Exercise 2**: Use `store.list_snapshots()` to get all snapshots, collect all file hashes, then walk `store.objects_dir` to find orphans.

- **Exercise 3**: Iceberg's real compaction requires using the table's rewrite operation. For this exercise, focus on measuring file sizes and estimating savings.

- **Exercise 4**: Consider using a JSON Lines file for the audit log (one entry per line). This makes appending efficient and the log human-readable.
