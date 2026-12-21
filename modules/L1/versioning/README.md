# 1.5 — Versioning, Reproducibility & Lakehouse Tables

| | |
|---|---|
| **Level** | L1 Beginner |
| **Type** | Build |
| **Time** | 5-6 hours |
| **Prerequisites** | 1.4 (Data Quality & Contracts) |
| **Competencies** | C04 (Data versioning), C16 (Lineage) |
| **Foundations** | F5 (Lineage & Auditability) |

## Learning objectives

By the end of this module, you will be able to:

1. **Implement** content-addressed storage from scratch and explain why hashing guarantees reproducibility
2. **Create** snapshots of data directories that can be restored exactly
3. **Compare** two versions of a dataset using diff to understand what changed
4. **Manage** Apache Iceberg tables with time travel for querying historical data
5. **Apply** schema evolution to add or remove columns without rewriting data
6. **Explain** why lineage tracking is essential for agent systems to trust their data sources (F5)

## The problem

Northpeak's ML team trained a fraud detection model that performed brilliantly: 98% precision on the test set. They shipped it to production on Monday. By Friday, the fraud team complained that the model was flagging too many legitimate orders.

Investigation revealed the problem: someone had "fixed a bug" in the data pipeline on Wednesday. The fix was correct—it removed duplicate transactions that were inflating fraud rates. But nobody knew the model was trained on the old, buggy data.

The team tried to retrain on the corrected data, but couldn't reproduce the original results for comparison. Why?

1. **No versioning**: The training data was overwritten when the pipeline ran. There was no way to access the data the model was actually trained on.

2. **No lineage**: Nobody knew which version of the data pipeline produced which dataset. The "bug fix" wasn't connected to any downstream models.

3. **No reproducibility**: Even the data scientist who built the model couldn't recreate the exact dataset. Random seeds weren't pinned, timestamps weren't recorded.

The model was retrained, but without being able to compare old-vs-new data, they couldn't explain the behavior change to stakeholders. The fix took two weeks. The business lost €47,000 to undetected fraud during that time.

This module teaches you to prevent these failures with proper versioning.

## The concept

### Content-addressed storage: Why hashing guarantees reproducibility

Content-addressed storage is a simple but powerful idea: **identify data by its content, not its name**.

Instead of storing a file at `/data/orders.parquet`, you hash the file contents (using SHA-256) and store it at `/.store/objects/a1b2c3...`. The hash *is* the identifier.

This provides three guarantees:

1. **Same content = same hash**: If you have hash `a1b2c3`, you know exactly what data it refers to, forever. The hash is computed from the bytes, so identical bytes produce identical hashes.

2. **Different content = different hash**: Even a single byte change produces a completely different hash. This catches corruption, tampering, or accidental changes.

3. **Deduplication**: If two datasets contain the same file, it's stored once. The hash is the same, so it points to the same object.

```mermaid
flowchart LR
    subgraph Input["Same Input"]
        A[orders_v1.parquet]
        B[orders_v1_copy.parquet]
    end

    subgraph Hash["Hash Function (SHA-256)"]
        H[SHA-256]
    end

    subgraph Output["Same Output"]
        O[a1b2c3d4e5f6...]
    end

    A --> H
    B --> H
    H --> O
```

> **Analogy**: Think of a hash like a fingerprint. Every person has a unique fingerprint determined by their biology. Every file has a unique hash determined by its bytes. You can verify someone's identity by their fingerprint without storing their entire body.

### Snapshots: Capturing state at a point in time

A **snapshot** captures the complete state of a directory at a moment in time. It records:

- Every file's path
- Every file's hash (content address)
- Every file's size and timestamp
- A snapshot ID (hash of all the file hashes)

When you snapshot a directory, the content-addressed store:

1. Hashes each file
2. Stores new files in the object store (skipping files it already has)
3. Creates a manifest listing all files and their hashes
4. Computes a snapshot ID from the manifest

Later, you can **checkout** any snapshot: the store copies files from the object store back to a directory, recreating the exact state.

```python
from aide.version import ContentAddressedStore
from pathlib import Path

# Create a store
store = ContentAddressedStore(root=Path(".aide-store"))

# Snapshot current data
v1 = store.snapshot(Path("data/"), message="Before bug fix")

# ... someone modifies data/orders.parquet ...

# Snapshot again
v2 = store.snapshot(Path("data/"), message="After bug fix")

# Restore v1 to a different directory
store.checkout(v1, Path("data_v1/"))

# Now you can compare data/ (current) with data_v1/ (old)
```

### Diff: Understanding what changed

Comparing two snapshots produces a **diff**: a list of changes between versions.

```python
changes = store.diff(v1, v2)
for change in changes:
    print(change)

# Output:
# M data/orders.parquet        # Modified
# + data/new_customers.csv     # Added
# - data/temp.json             # Deleted
```

This tells you exactly what changed, without loading the full datasets. When debugging a model that suddenly behaves differently, the diff points you to the data that changed.

### Apache Iceberg: Time travel and schema evolution

While content-addressed storage works for files, modern data platforms use **lakehouse table formats** like Apache Iceberg for structured data. Iceberg provides:

1. **Time travel**: Query data as it existed at any snapshot
2. **Schema evolution**: Add or remove columns without rewriting data
3. **ACID transactions**: Safe concurrent reads and writes
4. **Hidden partitioning**: Partition data without exposing it in queries

```mermaid
flowchart TD
    subgraph Iceberg["Apache Iceberg Table"]
        M[Metadata Layer]
        S1[Snapshot 1<br/>Jan 15]
        S2[Snapshot 2<br/>Jan 20]
        S3[Snapshot 3<br/>Jan 25]

        M --> S3
        S3 --> S2
        S2 --> S1
    end

    subgraph Data["Data Files (Parquet)"]
        D1[orders_001.parquet]
        D2[orders_002.parquet]
        D3[orders_003.parquet]
    end

    S1 --> D1
    S2 --> D1
    S2 --> D2
    S3 --> D1
    S3 --> D2
    S3 --> D3
```

#### Time travel queries

Iceberg remembers every snapshot. You can query any historical state:

```python
from aide.lakehouse import IcebergTableManager
from pathlib import Path
from datetime import datetime

manager = IcebergTableManager(warehouse=Path("warehouse/"))

# Read current data
current_df = manager.read("orders")

# Read as of a specific snapshot
old_df = manager.read_as_of("orders", snapshot_id=1)

# Read as of a timestamp
jan_15_df = manager.read_as_of(
    "orders",
    timestamp=datetime(2024, 1, 15, 12, 0, 0)
)
```

This is invaluable for debugging. When a model behaves unexpectedly, you can query the exact data it was trained on, even if the table has been updated since.

#### Schema evolution

Adding or removing columns is a metadata-only operation in Iceberg. No data files are rewritten.

```python
# Add a new column
evolution = manager.add_column(
    "orders",
    column_name="loyalty_points",
    column_type="long"
)

# Existing rows have NULL for the new column
# New rows can populate it

# Later, drop an unused column
manager.drop_column("orders", "deprecated_field")
```

The old data files still exist with their original schema. Iceberg handles the mapping transparently.

### Lineage basics (F5)

**Lineage** answers the question: "Where did this data come from?"

For agent systems, lineage is critical. When an agent uses data to make a decision, stakeholders need to know:

- What pipeline produced this data?
- When was it last updated?
- What transformations were applied?
- What raw sources contributed to it?

Without lineage, agents operate on data they can't verify. If the data is wrong, there's no way to trace back to the source of the problem.

In this module, we capture basic lineage through:

- **Snapshot messages**: Human-readable notes about what changed
- **Timestamps**: When each version was created
- **Manifest metadata**: Custom key-value pairs attached to snapshots

Module 3.4 builds on this foundation with OpenLineage integration for full pipeline-to-pipeline tracking.

## Build it

### Step 1: Create a content-addressed store

```python
# modules/L1/versioning/lab/versioner.py (excerpt)
from pathlib import Path

from aide.version import ContentAddressedStore

def setup_store(store_path: Path) -> ContentAddressedStore:
    """Create a content-addressed store for data versioning.

    Args:
        store_path: Where to create the store (e.g., .aide-store/).

    Returns:
        ContentAddressedStore ready for use.
    """
    return ContentAddressedStore(root=store_path)
```

### Step 2: Snapshot a dataset

```python
def snapshot_dataset(
    store: ContentAddressedStore,
    data_path: Path,
    message: str = "",
) -> str:
    """Create a snapshot of a dataset directory.

    Args:
        store: Content-addressed store.
        data_path: Path to data directory to snapshot.
        message: Optional message describing this version.

    Returns:
        Snapshot ID (content hash).
    """
    snapshot_id = store.snapshot(data_path, message=message)
    print(f"Snapshot created: {snapshot_id[:12]}...")
    print(f"Message: {message}")
    return snapshot_id
```

### Step 3: Compare two versions

```python
def compare_versions(
    store: ContentAddressedStore,
    old_id: str,
    new_id: str,
) -> list:
    """Compare two snapshots and return changes.

    Args:
        store: Content-addressed store.
        old_id: ID of the older snapshot.
        new_id: ID of the newer snapshot.

    Returns:
        List of Change objects.
    """
    changes = store.diff(old_id, new_id)

    print(f"Changes between {old_id[:8]} and {new_id[:8]}:")
    for change in changes:
        print(f"  {change}")

    return changes
```

### Step 4: Set up an Iceberg table

```python
from datetime import datetime
import polars as pl
from aide.lakehouse import IcebergTableManager

def setup_iceberg_table(
    warehouse_path: Path,
    table_name: str,
    initial_df: pl.DataFrame,
) -> IcebergTableManager:
    """Create an Iceberg table with initial data.

    Args:
        warehouse_path: Path to warehouse directory.
        table_name: Name for the table.
        initial_df: Initial data to load.

    Returns:
        IcebergTableManager for managing the table.
    """
    manager = IcebergTableManager(warehouse=warehouse_path)
    manager.create_table(table_name, initial_df)
    return manager
```

### Step 5: Time travel query

```python
def query_historical_data(
    manager: IcebergTableManager,
    table_name: str,
    snapshot_id: int,
) -> pl.DataFrame:
    """Query data as of a specific snapshot.

    Args:
        manager: Iceberg table manager.
        table_name: Name of the table.
        snapshot_id: Snapshot to query.

    Returns:
        DataFrame with historical data.
    """
    df = manager.read_as_of(table_name, snapshot_id=snapshot_id)
    print(f"Read {len(df)} rows from snapshot {snapshot_id}")
    return df
```

### Step 6: Schema evolution

```python
def evolve_schema(
    manager: IcebergTableManager,
    table_name: str,
) -> None:
    """Demonstrate schema evolution.

    Args:
        manager: Iceberg table manager.
        table_name: Name of the table.
    """
    # Add a new column
    evolution = manager.add_column(
        table_name,
        column_name="processed_at",
        column_type="timestamp",
    )
    print(f"Schema evolution: {evolution.changes}")
    print(f"New schema: {evolution.new_schema}")
```

## Use it

Generate sample data and run the versioning workflow:

```bash
# Generate test data
python modules/L1/versioning/lab/generate_data.py

# Run your solution
python modules/L1/versioning/lab/versioner.py

# View the snapshots
ls -la .aide-store/snapshots/

# View Iceberg table history
python -c "
from pathlib import Path
from aide.lakehouse import IcebergTableManager

manager = IcebergTableManager(warehouse=Path('warehouse/'))
for snapshot in manager.list_snapshots('orders'):
    print(f'{snapshot.snapshot_id}: {snapshot.timestamp}')
"
```

Expected output:
```
Snapshot created: a1b2c3d4e5f6...
Message: Initial version
Changes between a1b2c3d4 and e5f6g7h8:
  M orders/week1.parquet
  + orders/week2.parquet
Read 1000 rows from snapshot 1
Schema evolution: ['Added column: processed_at (timestamp)']
```

## Ship it

This module adds to `aide/`:

| File | Purpose |
|------|---------|
| `aide/version/__init__.py` | Package exports |
| `aide/version/cas.py` | `ContentAddressedStore`, `Snapshot`, `Change`, `ChangeType` |
| `aide/lakehouse/__init__.py` | Package exports |
| `aide/lakehouse/tables.py` | `IcebergTableManager`, `TableSnapshot`, `SchemaEvolution` |

**Used by later modules**:
- Module 3.4 builds on lineage basics with OpenLineage
- Module 4.1 uses Iceberg for large-scale data processing
- Gate G1 requires versioned datasets

## Failure modes & debugging

### F1: Lost training data

**Symptom**: Model behaves unexpectedly after retraining, but you can't compare to the old training data because it was overwritten.

**Cause**: No versioning. Data was updated in place without snapshots.

**Detection**: Check if `.aide-store/snapshots/` or Iceberg table history exists. If not, you have no history.

**Fix**: Always snapshot before modifying data. Use `store.snapshot()` or Iceberg's automatic snapshots.

**Foundation broken**: F5 (Lineage) — no audit trail for data changes.

### F2: Hash mismatch on checkout

**Symptom**: `store.checkout()` fails with "corrupted object" error.

**Cause**: Object file in the store was modified or corrupted after storage.

**Detection**: Call `store.verify_snapshot(snapshot_id)` to check integrity.

**Fix**: Restore from backup or regenerate from source. This is why you keep raw data in a raw zone (Module 1.1).

**Foundation broken**: F5 (Lineage) — reproducibility chain is broken.

### F3: Time travel fails with "snapshot not found"

**Symptom**: `manager.read_as_of(timestamp=...)` raises error even though data should exist.

**Cause**: Snapshots were expired (vacuumed) beyond the retention period, or the timestamp is before the first snapshot.

**Detection**: Call `manager.list_snapshots()` to see available history.

**Fix**: Adjust retention settings in production. For past data, check backups.

**Foundation broken**: F1 (Freshness) + F5 (Lineage) — historical context is lost.

### F4: Schema evolution breaks downstream queries

**Symptom**: Query fails after schema change with "column not found" or type error.

**Cause**: Schema evolved (column renamed/dropped) but downstream code wasn't updated.

**Detection**: Compare `evolution.old_schema` with `evolution.new_schema` before applying changes. Run validation queries.

**Fix**: Update downstream code or revert schema change. Iceberg allows rollback.

**Foundation broken**: F3 (Semantic Clarity) — schema meaning changed without coordination.

## Going deeper

**Why not just use Git for data?**

Git stores entire file snapshots and diffs. For small files (code), this is fine. For large data files (100MB+ Parquet), Git becomes slow and storage-inefficient. Git LFS helps but adds complexity.

Content-addressed storage with explicit snapshot manifests is simpler for data: you control what gets hashed, stored, and garbage-collected.

**Why Iceberg over Delta Lake or Hudi?**

All three lakehouse formats provide time travel and schema evolution. Iceberg has:
- Cleaner specification and broader ecosystem support
- Better hidden partitioning (no partition columns in queries)
- PyIceberg library for Python-native access

For this course, Iceberg's simplicity makes it easier to teach. The concepts transfer to Delta and Hudi.

**What about DVC?**

DVC (Data Version Control) is a production-ready tool that wraps Git for data versioning. After building content-addressed storage from scratch, you understand what DVC does internally.

The recommended production workflow:
1. Use DVC for file-based datasets (CSV, Parquet files)
2. Use Iceberg for queryable tables (append-heavy workloads)
3. Use Git for code and small configs

## Lab

See [LAB.md](LAB.md) for the hands-on exercise: version a dataset, compare versions, and time-travel with Iceberg.

```bash
make lab M=1.5          # Run the lab
make grade M=1.5        # Check your solution
make hint M=1.5 N=1     # Get a hint if stuck
make checkpoint M=1.5   # Install solution to continue
```

## Exercises

See [exercises.md](exercises.md) for additional practice.

## Check yourself

See [quiz.md](quiz.md) for self-assessment questions.

## Key terms

| Term | What people say | Precise definition |
|------|----------------|-------------------|
| Content-addressed storage | "Hash-based storage" | Storage system where content is identified by its cryptographic hash, ensuring identical content has identical addresses |
| Snapshot | "A version" | Complete captured state of a directory at a point in time, identified by a content hash |
| Time travel | "Query old data" | Ability to read data as it existed at a previous snapshot or timestamp |
| Schema evolution | "Add columns without rewriting" | Modifying table structure (add/drop columns, change types) without rewriting existing data files |
| Lakehouse | "Data lake + warehouse" | Architecture combining cheap storage (like S3) with structured table formats (like Iceberg) for analytics |
| Lineage | "Data provenance" | Record of a dataset's origin, transformations, and downstream uses |

## Further reading

1. Apache Iceberg Documentation. ["Iceberg Table Spec"](https://iceberg.apache.org/spec/) — The authoritative specification for Iceberg table format.

2. Databricks Engineering Blog. ["Delta Lake Deep Dive"](https://www.databricks.com/blog/2020/09/08/diving-into-delta-lake-unpacking-the-transaction-log.html) — Comparative understanding of lakehouse formats.

3. DVC Documentation. ["Data and Model Versioning"](https://dvc.org/doc) — Production tool for versioning ML data and models.

4. Martin Kleppmann. ["Designing Data-Intensive Applications"](https://dataintensive.net/), Chapter 3 — Storage and retrieval fundamentals including content-addressing.

5. Armbrust et al. ["Delta Lake: High-Performance ACID Table Storage over Cloud Object Stores"](https://www.vldb.org/pvldb/vol13/p3411-armbrust.pdf) — Academic paper on lakehouse design principles.
