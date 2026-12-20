# 1.2 — Ingestion

| | |
|---|---|
| **Level** | L1 Beginner |
| **Type** | Build |
| **Time** | 5-6 hours |
| **Prerequisites** | 1.1 (Data Management) |
| **Competencies** | C01 (Ingestion & incremental loading) |
| **Foundations** | F1 (Freshness), F5 (Lineage) |

## Learning objectives

By the end of this module, you will be able to:

1. **Explain** why idempotency is essential for reliable data pipelines
2. **Implement** an incremental ingester that tracks position with checkpoints
3. **Build** retry logic with exponential backoff for handling transient failures
4. **Resume** an interrupted ingestion from exactly where it stopped
5. **Record** ingestion timestamps for freshness tracking (F1)

## The problem

Northpeak's data team built a pipeline that ingested customer support tickets from their CRM API. It ran nightly and processed about 50,000 tickets. One night, the API rate-limited the pipeline after 32,000 records. The pipeline crashed.

The team restarted it the next morning. The pipeline started from the beginning—re-ingesting all 50,000+ tickets, including 32,000 duplicates. When these duplicates reached the ML training pipeline, the model started memorizing specific tickets instead of learning patterns. The model's production accuracy dropped from 87% to 71%.

The fix wasn't complex: add checkpointing. But discovering the problem took two weeks and cost the team a sprint's worth of debugging.

This module teaches you to build ingesters that:
- **Never duplicate data** (idempotent)
- **Resume after failures** (checkpointed)
- **Handle transient errors gracefully** (retry with backoff)
- **Track when data was ingested** (freshness metadata)

## The concept

### Idempotency: The same operation, the same result

An operation is **idempotent** if running it multiple times produces the same result as running it once. For data ingestion:

- **Idempotent**: "Insert record if it doesn't exist" → safe to retry
- **Not idempotent**: "Append record to table" → duplicates on retry

Idempotency is your safety net. When a pipeline fails and restarts (and they always do eventually), idempotent operations don't corrupt your data.

```mermaid
flowchart LR
    subgraph NonIdempotent["Non-Idempotent Pipeline"]
        N1[Run 1: 100 records] --> N2[Crash at 70]
        N2 --> N3[Run 2: 100 records]
        N3 --> N4[Result: 170 records<br/>70 duplicates]
    end

    subgraph Idempotent["Idempotent Pipeline"]
        I1[Run 1: 100 records] --> I2[Crash at 70<br/>Checkpoint saved]
        I2 --> I3[Run 2: Resume from 70]
        I3 --> I4[Result: 100 records<br/>0 duplicates]
    end
```

### Checkpoints: Remember where you stopped

A **checkpoint** is a saved position in your ingestion. When the pipeline restarts, it reads the checkpoint and resumes from that position.

```python
@dataclass
class Checkpoint:
    source_id: str                     # Which source this checkpoint is for
    last_position: int | str | None    # Last processed offset/cursor
    last_timestamp: datetime | None    # For time-based incremental
    records_processed: int             # Total count for verification
    last_updated: datetime             # When checkpoint was saved
```

Good checkpoints are:

1. **Atomic**: Saved after each successful batch, not mid-batch
2. **Persistent**: Stored on disk, survive process restarts
3. **Minimal**: Store only what's needed to resume

> **Analogy**: Checkpoints are like bookmarks. When you stop reading a book, you don't start over from page 1 next time—you continue from your bookmark.

### Incremental loading patterns

There are three main approaches to incremental loading:

**1. Position-based (offset)**
```
Run 1: Read lines 0-999, checkpoint position=1000
Run 2: Read lines 1000-1999, checkpoint position=2000
```
Best for: Files, message queues, paginated APIs with stable ordering.

**2. Timestamp-based**
```
Run 1: Read records where updated_at > checkpoint_timestamp
Run 2: Read records where updated_at > new_checkpoint_timestamp
```
Best for: APIs and databases with reliable timestamps.

**3. Change Data Capture (CDC)**
```
Run 1: Read change log entries 1-500
Run 2: Read change log entries 501-1000
```
Best for: Databases with change tracking (covered in Module 3.6).

### Retry with exponential backoff

Transient failures happen: network timeouts, rate limits, service restarts. Naive retries can make things worse by hammering a struggling service.

**Exponential backoff** waits longer between each retry:

```
Attempt 1: Fail → wait 1 second
Attempt 2: Fail → wait 2 seconds
Attempt 3: Fail → wait 4 seconds
Attempt 4: Fail → wait 8 seconds
Attempt 5: Success!
```

**Jitter** adds randomness so multiple clients don't all retry at the same instant:

```
Attempt 1: Fail → wait 1.0 + random(0, 0.25) = 1.17 seconds
Attempt 2: Fail → wait 2.0 + random(0, 0.50) = 2.34 seconds
```

### Recording ingestion time (F1: Freshness)

Every record should know when it was ingested. This enables:

1. **Freshness checks**: "Is this data less than 24 hours old?"
2. **Debugging**: "Which pipeline run ingested this record?"
3. **Reprocessing**: "Re-ingest everything from March 15th"

```python
record["_ingested_at"] = datetime.now().isoformat()
record["_source_id"] = "crm_tickets"
record["_batch_id"] = batch_id
```

## Build it

### Step 1: Create a checkpointed ingester

```python
# aide/ingest/base.py (excerpt)
class IncrementalIngester(ABC):
    """Abstract base class for checkpoint-based ingestion."""

    def __init__(self, source_id: str, checkpoint_dir: Path):
        self.source_id = source_id
        self.checkpoint_dir = checkpoint_dir
        self._checkpoint_path = checkpoint_dir / f"{source_id}_checkpoint.json"

    def ingest(self, checkpoint: Checkpoint | None = None) -> IngestResult:
        """Run ingestion, resuming from checkpoint if available."""
        # Load or create checkpoint
        if checkpoint is None:
            checkpoint = self.load_checkpoint()
        if checkpoint is None:
            checkpoint = Checkpoint(source_id=self.source_id)

        # Read records incrementally
        records = []
        for record in self._read_records(checkpoint):
            record["_ingested_at"] = datetime.now().isoformat()
            records.append(record)

        # Update checkpoint
        new_checkpoint = Checkpoint(
            source_id=self.source_id,
            last_position=last_position,
            records_processed=checkpoint.records_processed + len(records),
        )

        # Save checkpoint (atomic!)
        self.save_checkpoint(new_checkpoint)

        return IngestResult(
            records_ingested=len(records),
            checkpoint=new_checkpoint,
            ingested_at=datetime.now(),
        )

    @abstractmethod
    def _read_records(self, checkpoint: Checkpoint) -> Iterator[dict]:
        """Subclasses implement source-specific reading."""
        ...
```

### Step 2: Implement file-based ingestion

```python
# aide/ingest/base.py (excerpt)
class FileIngester(IncrementalIngester):
    """Ingester for JSONL files with line-based checkpointing."""

    def __init__(self, source_id: str, input_path: Path, checkpoint_dir: Path):
        super().__init__(source_id, checkpoint_dir)
        self.input_path = input_path

    def _read_records(self, checkpoint: Checkpoint) -> Iterator[dict]:
        start_line = int(checkpoint.last_position or 0)

        with open(self.input_path) as f:
            for line_num, line in enumerate(f):
                if line_num < start_line:
                    continue  # Skip already processed

                record = json.loads(line.strip())
                record["position"] = line_num + 1  # For checkpoint
                yield record
```

### Step 3: Add retry logic

```python
# aide/ingest/retry.py
@dataclass
class RetryConfig:
    max_attempts: int = 3
    base_delay: float = 1.0
    max_delay: float = 60.0
    exponential_base: float = 2.0
    jitter: bool = True

def retry_with_backoff(config: RetryConfig | None = None):
    """Decorator for retrying functions with exponential backoff."""

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(config.max_attempts):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == config.max_attempts - 1:
                        raise
                    delay = config.get_delay(attempt)
                    time.sleep(delay)
        return wrapper
    return decorator
```

## Use it

Create and run an incremental file ingester:

```bash
# Generate sample ticket data
python modules/L1/data_management/lab/generate_data.py

# Run the ingester
python -c "
from pathlib import Path
from aide.ingest import FileIngester

ingester = FileIngester(
    source_id='tickets',
    input_path=Path('data/tickets.jsonl'),
    checkpoint_dir=Path('checkpoints'),
    output_dir=Path('data/bronze/tickets'),
)

# First run - processes all records
result = ingester.ingest()
print(f'Ingested: {result.records_ingested} records')
print(f'Checkpoint: {result.checkpoint.last_position}')

# Second run - no new records
result = ingester.ingest()
print(f'Ingested: {result.records_ingested} records (should be 0)')
"
```

Expected output:
```
Ingested: 1000 records
Checkpoint: 1000
Ingested: 0 records (should be 0)
```

## Ship it

This module adds to `aide/`:

| File | Purpose |
|------|---------|
| `aide/ingest/__init__.py` | Package exports |
| `aide/ingest/base.py` | `Checkpoint`, `IngestResult`, `IncrementalIngester`, `FileIngester` |
| `aide/ingest/retry.py` | `RetryConfig`, `retry_with_backoff` |

**Used by later modules**:
- Module 2.2 extends for API connectors with pagination
- Module 3.2 uses for orchestrated pipeline ingestion
- Module 3.6 extends for CDC streaming

## Failure modes & debugging

### F1: Duplicate records after restart

**Symptom**: Record counts increase after pipeline restarts. Downstream models degrade.

**Cause**: No checkpoint, or checkpoint not saved before crash.

**Detection**: Compare `records_processed` in checkpoint vs actual table count. Use idempotent writes (upsert by ID).

**Foundation broken**: F1 (Freshness) — can't trust record counts; F2 (Data Quality) — duplicates corrupt statistics.

### F2: Checkpoint saved but records not written

**Symptom**: Missing records. Gaps in data.

**Cause**: Checkpoint saved before records persisted. Non-atomic operations.

**Detection**: Compare last checkpoint position to actual last record. Add checksums to verify completeness.

**Foundation broken**: F1 (Freshness) — data is incomplete.

### F3: Retry storm during outage

**Symptom**: Pipeline crashes repeatedly. API returns 429/503. Service overwhelmed.

**Cause**: Immediate retries without backoff. No jitter causing thundering herd.

**Detection**: Check retry logs for rapid repeated failures. Monitor API rate limit headers.

**Foundation broken**: F5 (Lineage) — can't trace which pipeline run caused issues.

### F4: Stale checkpoint after source reset

**Symptom**: Pipeline skips records. Checkpoint points past current data.

**Cause**: Source data was reloaded/reset, but checkpoint wasn't cleared.

**Detection**: Track source file hash in checkpoint metadata. Alert when hash changes.

**Foundation broken**: F1 (Freshness) — data is incomplete.

## Going deeper

**What about exactly-once semantics?** True exactly-once is hard. Most systems provide at-least-once (may duplicate) or at-most-once (may lose). Design for at-least-once with idempotent downstream processing.

**When to checkpoint?** After each batch completes, before starting the next. Never checkpoint mid-batch. Batch size is a tradeoff: larger = faster, smaller = less re-work on failure.

**Checkpoint storage**: Files work for single-process pipelines. For distributed systems, use a database or key-value store. Some orchestrators (Prefect, Dagster) provide built-in state management.

## Lab

See [LAB.md](LAB.md) for the hands-on exercise: build an idempotent ingester that resumes after a simulated crash.

```bash
make lab M=1.2          # Run the lab
make grade M=1.2        # Check your solution
make hint M=1.2 N=1     # Get a hint if stuck
make checkpoint M=1.2   # Install solution to continue
```

## Exercises

See [exercises.md](exercises.md) for additional practice.

## Check yourself

See [quiz.md](quiz.md) for self-assessment questions.

## Key terms

| Term | What people say | Precise definition |
|------|----------------|-------------------|
| Idempotent | "Safe to retry" | An operation that produces the same result regardless of how many times it's executed |
| Checkpoint | "Save your progress" | Persistent state that enables resuming an operation from a specific position |
| Incremental load | "Only get new stuff" | Loading only records that are new or changed since the last load |
| Exponential backoff | "Wait longer each time" | Retry strategy where delay doubles (or grows exponentially) with each attempt |
| Jitter | "Random wait" | Random variance added to retry delays to prevent thundering herd |
| Ingestion timestamp | "_ingested_at" | The time when a record entered the data pipeline, distinct from source timestamp |

## Further reading

1. Kleppmann, Martin. "Designing Data-Intensive Applications" (2017), Chapter 11: Stream Processing — covers exactly-once semantics and idempotency.

2. AWS Architecture Blog. ["Exponential Backoff and Jitter"](https://aws.amazon.com/blogs/architecture/exponential-backoff-and-jitter/) — visual explanation of backoff strategies.

3. Narkhede et al. "Kafka: The Definitive Guide" (2017) — covers offset-based checkpointing in depth.

4. Google SRE Book. ["Handling Overload"](https://sre.google/sre-book/handling-overload/) — why retry storms happen and how to prevent them.

5. Prefect Documentation. ["State Management"](https://docs.prefect.io/concepts/states/) — how modern orchestrators handle checkpointing.
