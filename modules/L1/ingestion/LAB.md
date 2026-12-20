# Lab 1.2 — Idempotent Incremental Ingestion

## Context

Northpeak's support ticket system exports data as JSONL files. These exports can be large (100K+ lines), and the ingestion pipeline sometimes crashes mid-way through. When it restarts, you need to continue from where you stopped—not start over.

Your task is to build a resumable ingester that:
1. Tracks position using checkpoints
2. Resumes after a simulated crash
3. Never produces duplicate records
4. Records ingestion timestamps for freshness tracking

## Tasks

### Task 1: Load and understand the checkpoint (10 points)

Implement checkpoint loading and saving.

```python
# TODO: Implement load_checkpoint() to read from JSON file
# TODO: Return None if file doesn't exist
# test_checkpoint_persistence checks this
```

### Task 2: Create a file ingester (20 points)

Implement the `_read_records` method for JSONL ingestion.

```python
# TODO: Read JSONL file line by line
# TODO: Skip lines before checkpoint.last_position
# TODO: Add position and _ingested_at to each record
# test_file_ingester_basic checks this
```

### Task 3: Resume after simulated crash (25 points)

The test will simulate a crash by injecting an error mid-ingestion. Your ingester must resume from the checkpoint.

```python
# TODO: Ensure checkpoint is saved after each batch
# TODO: Resume from last_position on restart
# test_resume_after_crash checks this
```

### Task 4: Verify idempotency (15 points)

Running the ingester twice on unchanged data should produce no new records.

```python
# TODO: Track file hash in checkpoint metadata
# TODO: Return 0 records if file unchanged and fully processed
# test_idempotent_rerun checks this
```

### Task 5: Implement retry with backoff (15 points)

Wrap a function with retry logic that uses exponential backoff.

```python
# TODO: Implement retry decorator
# TODO: Use exponential backoff with jitter
# test_retry_with_backoff checks this
```

### Task 6: Detect source changes (15 points)

If the source file changes, the ingester should detect it.

```python
# TODO: Store file hash in checkpoint
# TODO: Implement is_file_changed() method
# test_detect_file_change checks this
```

## Acceptance criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Checkpoint saves and loads correctly | `test_checkpoint_persistence` | 10 |
| File ingester processes all records | `test_file_ingester_basic` | 20 |
| Resumes from checkpoint after crash | `test_resume_after_crash` | 25 |
| No duplicates on idempotent rerun | `test_idempotent_rerun` | 15 |
| Retry with exponential backoff works | `test_retry_with_backoff` | 15 |
| Detects when source file changes | `test_detect_file_change` | 15 |
| **Total** | | **100** |

## How to run

```bash
# Generate test data
python modules/L1/ingestion/lab/generate_data.py

# Run your solution
python modules/L1/ingestion/lab/ingester.py

# Run tests
make test M=1.2

# Or directly:
pytest modules/L1/ingestion/lab/tests/ -v

# Grade your work
make grade M=1.2
```

## Common errors

### "No checkpoint found to resume"

You're calling `resume()` before any ingestion has run. Call `ingest()` first to create the initial checkpoint.

### "Records duplicated after restart"

Your checkpoint is being saved before records are persisted, or your _read_records doesn't skip already-processed lines.

### "Retry not waiting between attempts"

Make sure your retry logic actually calls `time.sleep()`. Check that the delay calculation uses exponential growth.

### "File hash not in checkpoint"

You need to save the file hash to `checkpoint.metadata["file_hash"]` after ingestion completes.

## Stretch goals (ungraded)

1. **Batch checkpointing**: Instead of one checkpoint at the end, save checkpoints every N records to minimize re-work.

2. **API ingester**: Create a subclass that ingests from the fake tickets API (port 9005) with cursor-based pagination.

3. **Parallel ingestion**: Modify the ingester to process multiple files in parallel while maintaining correct checkpoints.
