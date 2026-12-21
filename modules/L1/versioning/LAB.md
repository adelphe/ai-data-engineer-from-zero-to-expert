# Lab 1.5 — Versioning & Time Travel

## Context

You are building the versioning infrastructure for Northpeak's ML platform. After a production incident where nobody could trace back which data version was used to train a problematic model, leadership has mandated that all training data must be versioned with full reproducibility.

Your task is to implement:
1. Content-addressed storage for file-based datasets
2. Snapshot and restore operations
3. Version comparison (diff)
4. Iceberg table management with time travel
5. Schema evolution

## Tasks

### Task 1: Set up content-addressed store (10 points)

Create a content-addressed store and verify it's ready for use.

```python
# TODO: Create a ContentAddressedStore at the given path
# TODO: Verify the store directories exist
# test_setup_store checks this
```

### Task 2: Snapshot a data directory (15 points)

Snapshot the generated orders data and return the snapshot ID.

```python
# TODO: Call store.snapshot() on the data directory
# TODO: Include a descriptive message
# TODO: Return the snapshot ID
# test_snapshot_data checks this
```

### Task 3: Modify data and create second snapshot (10 points)

Modify the data (add new files), create a second snapshot, and verify both snapshots exist.

```python
# TODO: Add new data files to the directory
# TODO: Create another snapshot with a different message
# TODO: Return the new snapshot ID
# test_second_snapshot checks this
```

### Task 4: Compare two versions with diff (15 points)

Compare the two snapshots and identify what changed.

```python
# TODO: Call store.diff() with the two snapshot IDs
# TODO: Return the list of changes
# TODO: Changes should include ADDED, MODIFIED, or DELETED
# test_diff_versions checks this
```

### Task 5: Checkout an old version (15 points)

Restore an old snapshot to a new directory and verify the contents match.

```python
# TODO: Call store.checkout() to restore a snapshot
# TODO: Verify the restored files have correct hashes
# test_checkout_version checks this
```

### Task 6: Create an Iceberg table (10 points)

Create an Iceberg table from a DataFrame and verify it can be read.

```python
# TODO: Create an IcebergTableManager
# TODO: Create a table with the given DataFrame
# TODO: Read back the data and verify row count
# test_create_iceberg_table checks this
```

### Task 7: Time travel query (15 points)

Append data to the table, then query the original version using time travel.

```python
# TODO: Append new data to the table
# TODO: Get the list of snapshots
# TODO: Query the first snapshot using read_as_of()
# TODO: Verify it has the original row count
# test_time_travel checks this
```

### Task 8: Schema evolution (10 points)

Add a new column to the table and verify the schema changed.

```python
# TODO: Add a new column using add_column()
# TODO: Verify the new schema contains the column
# TODO: Return the SchemaEvolution record
# test_schema_evolution checks this
```

## Acceptance criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Store directories created correctly | `test_setup_store` | 10 |
| First snapshot captures all files | `test_snapshot_data` | 15 |
| Second snapshot created with new data | `test_second_snapshot` | 10 |
| Diff correctly identifies changes | `test_diff_versions` | 15 |
| Checkout restores exact data | `test_checkout_version` | 15 |
| Iceberg table created and readable | `test_create_iceberg_table` | 10 |
| Time travel returns historical data | `test_time_travel` | 15 |
| Schema evolution adds column | `test_schema_evolution` | 10 |
| **Total** | | **100** |

## How to run

```bash
# Generate test data
python modules/L1/versioning/lab/generate_data.py

# Run your solution
python modules/L1/versioning/lab/versioner.py

# Run tests
make test M=1.5

# Or directly:
pytest modules/L1/versioning/lab/tests/ -v

# Grade your work
make grade M=1.5
```

## Common errors

### "Path does not exist"

The data directory wasn't created before snapshotting. Run `generate_data.py` first, or check that your path is correct.

### "Snapshot not found"

You're trying to access a snapshot ID that doesn't exist. Make sure you saved the snapshot ID returned by `store.snapshot()`.

### "Object missing from store"

A file was deleted from the object store. The store may be corrupted. Delete `.aide-store/` and start fresh.

### "Table already exists"

You're trying to create a table that already exists. Either use a different name or delete the warehouse directory to start fresh.

### "No snapshot found at or before timestamp"

The timestamp you're querying is before the first snapshot was created. Check `manager.list_snapshots()` to see available timestamps.

## Stretch goals (ungraded)

1. **Garbage collection**: Implement a function that deletes unreferenced objects from the store (use `store.gc()`).

2. **Snapshot verification**: Add integrity checking that verifies all objects in a snapshot exist and have correct hashes.

3. **DVC integration**: Write a function that initializes DVC in the repository and shows how the same versioning concepts work with DVC commands.

4. **Iceberg rollback**: Implement a function that rolls back a table to a previous snapshot, undoing recent changes.
