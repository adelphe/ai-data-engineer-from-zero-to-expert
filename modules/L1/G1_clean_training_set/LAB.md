# Lab G1 — Clean Training Set

## Context

Northpeak Outfitters wants to build an ML model to automatically classify support tickets. They've exported 18 months of ticket history, but the export is messy and needs to be transformed into a production-ready training dataset.

This gate assessment tests your combined skills from L1:

- **1.1**: Dataset management, manifests, leakage-free splitting
- **1.2**: Incremental ingestion with checkpoints
- **1.3**: Cleaning, deduplication, PII detection
- **1.4**: Quality gates and validation
- **1.5**: Versioning with content-addressed storage

You'll work with ~1,500 tickets containing intentionally injected defects:
- ~3% duplicate tickets (same ID, different timestamps)
- ~5% contain PII (email addresses, phone numbers)
- ~2% have invalid priority values
- ~1% have empty subjects

---

## Tasks

### Task 1: Ingest Tickets with Checkpointing

Implement `ingest_tickets()` that reads the JSONL file and creates a checkpoint for resumption.

Requirements:
- Load tickets from the source JSONL file
- Track progress with line numbers for resumption
- If a checkpoint exists, resume from the last processed line
- Return an `IngestResult` with the ingested DataFrame and checkpoint

**Test:** `test_ingest_tickets`, `test_ingest_resume`

### Task 2: Normalize Text Fields

Implement `normalize_tickets()` that cleans text in the subject and body fields.

Requirements:
- Apply Unicode normalization (NFKC)
- Strip leading/trailing whitespace
- Collapse multiple whitespace characters into single spaces
- Handle null values gracefully

**Test:** `test_normalize_text`

### Task 3: Remove Duplicates

Implement `deduplicate_tickets()` that removes duplicate tickets by ID.

Requirements:
- Use the `id` column as the deduplication key
- When duplicates exist, keep the most recent one (by `updated_at`)
- Return both the deduplicated DataFrame and count of removed duplicates

**Test:** `test_deduplicate`

### Task 4: Detect and Redact PII

Implement `redact_pii()` that finds and redacts PII in ticket text.

Requirements:
- Detect email addresses in `body` and `subject` columns
- Detect phone numbers (US format) in `body` column
- Replace detected PII with `[REDACTED]`
- Return the redacted DataFrame and count of redactions

**Test:** `test_pii_detection`, `test_pii_redaction`

### Task 5: Create Quality Gate

Implement `create_quality_gate()` that returns a configured `QualityGate`.

Requirements:
- Check freshness: data must be from the last 2 years
- Check volume: must have at least 100 tickets
- Check priority: must be one of `["low", "medium", "high", "urgent"]`
- Check subject: must not be empty
- Gate must fail closed (block on failure)

**Test:** `test_quality_gate_passes`, `test_quality_gate_blocks`

### Task 6: Run Quality Validation

Implement `validate_tickets()` that runs the quality gate on the data.

Requirements:
- Run the quality gate
- If the gate fails, raise `ValueError` with the failed checks
- If the gate passes, return the validation result
- Quarantine rows that violate business rules (don't remove them yet)

**Test:** `test_validation_passes`, `test_validation_fails`

### Task 7: Split Without Leakage

Implement `split_tickets()` that creates leakage-free train/val/test splits.

Requirements:
- Use `LeakageFreeSplitter` with group_col=`customer_id` and time_col=`created_at`
- Use ratios (0.7, 0.15, 0.15) for train/val/test
- Validate that no customer appears in multiple splits
- Validate temporal ordering (train < val < test chronologically)

**Test:** `test_split_ratios`, `test_no_leakage`, `test_temporal_order`

### Task 8: Version the Dataset

Implement `version_dataset()` that creates a content-addressed snapshot.

Requirements:
- Use `ContentAddressedStore` to create a snapshot
- Save splits as Parquet files before versioning
- Return the snapshot hash

**Test:** `test_version_snapshot`, `test_version_reproducible`

### Task 9: Create Dataset Manifest

Implement `create_manifest()` that generates a complete `DatasetManifest`.

Requirements:
- Include all split information with hashes
- Include a `DatasetCard` with title, description, limitations
- Record the source hash and authoritative source
- Save manifest and card to the output directory

**Test:** `test_manifest_complete`, `test_dataset_card`

### Task 10: Run Full Pipeline

Implement `run_pipeline()` that orchestrates all steps and produces the final dataset.

Requirements:
- Call all previous functions in order
- Handle errors gracefully (quality gate failures, etc.)
- Print progress for each step
- Return a `PipelineResult` dataclass with all statistics

**Test:** `test_full_pipeline`, `test_pipeline_produces_valid_output`

---

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Ingestion loads all tickets from JSONL | `test_ingest_tickets` | 5 |
| Ingestion resumes from checkpoint | `test_ingest_resume` | 5 |
| Text normalization applies correctly | `test_normalize_text` | 5 |
| Duplicates removed by ID, keeping newest | `test_deduplicate` | 10 |
| PII detection finds emails and phones | `test_pii_detection` | 10 |
| PII redaction replaces with placeholder | `test_pii_redaction` | 5 |
| Quality gate configured correctly | `test_quality_gate_passes` | 5 |
| Quality gate blocks bad data | `test_quality_gate_blocks` | 5 |
| Validation passes on clean data | `test_validation_passes` | 5 |
| Validation raises on bad data | `test_validation_fails` | 5 |
| Split ratios approximately correct | `test_split_ratios` | 5 |
| No customer leakage between splits | `test_no_leakage` | 10 |
| Temporal order maintained | `test_temporal_order` | 5 |
| Versioning creates reproducible snapshot | `test_version_snapshot` | 5 |
| Re-versioning produces same hash | `test_version_reproducible` | 5 |
| Manifest includes all required fields | `test_manifest_complete` | 5 |
| Full pipeline runs end-to-end | `test_full_pipeline` | 10 |

**Total: 110 points** (100 for passing, 10 bonus)

**Passing score: 70/100**

---

## Agent-Ready Scorecard

This gate also runs the agent-ready scorer on your pipeline. To pass, you need:

| Foundation | Minimum Score | How to Achieve |
|------------|---------------|----------------|
| F1: Freshness | 1/3 | Record ingestion timestamp in manifest |
| F2: Data Quality | 1/3 | Quality gate blocks bad batches |
| F5: Lineage | 1/3 | Version control with content hashes |

The scorecard result is logged but doesn't affect your grade. It's practice for G2+.

---

## How to Run

```bash
# Generate the messy test data
python -m modules.L1.G1_clean_training_set.lab.generate_data

# Run all lab tests
make lab M=G1

# Run specific test
pytest modules/L1/G1_clean_training_set/lab/tests/test_pipeline.py::test_no_leakage -v

# Check your grade
make grade M=G1

# Get hints (1=nudge, 2=approach, 3=near-solution)
make hint M=G1 N=1
```

---

## Starter Code

The starter code is in `modules/L1/G1_clean_training_set/lab/pipeline.py`. Each function has a docstring explaining the expected input and output.

```python
# Example function signature
@dataclass
class PipelineResult:
    """Result of running the full pipeline."""

    records_ingested: int
    duplicates_removed: int
    pii_redactions: int
    train_size: int
    val_size: int
    test_size: int
    snapshot_hash: str
    manifest_path: Path


def run_pipeline(
    source_path: Path,
    output_dir: Path,
    checkpoint_dir: Path,
    version_store_dir: Path,
) -> PipelineResult:
    """Run the complete clean training set pipeline.

    Args:
        source_path: Path to the messy JSONL source file.
        output_dir: Directory for the final dataset.
        checkpoint_dir: Directory for checkpoint files.
        version_store_dir: Directory for version store.

    Returns:
        PipelineResult with statistics from the pipeline run.
    """
    # TODO: Implement this function
    # Test: test_full_pipeline
    raise NotImplementedError("Implement run_pipeline")
```

---

## Common Errors

### "AssertionError: Expected 0 leaked customers, got 15"

You're not grouping by customer when splitting. Use `LeakageFreeSplitter` with the `group_col` parameter:

```python
# Wrong: random split
df.sample(fraction=0.7)

# Right: group-based split
splitter.split(df, group_col="customer_id", time_col="created_at", ratios=(0.7, 0.15, 0.15))
```

### "Quality gate fails with 'freshness_check'"

The timestamp column might be a string, not a datetime. Convert before validation:

```python
df = df.with_columns(pl.col("created_at").str.to_datetime())
```

### "PII count is 0 but data has emails"

Make sure you're checking the right columns and your regex patterns are correct:

```python
# Check both subject and body
pii_cols = ["body", "subject"]

# Email regex
email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
```

### "Duplicate removal keeps wrong record"

When deduplicating, sort by `updated_at` descending before deduplicating to keep the most recent:

```python
# Sort to keep newest
df = df.sort("updated_at", descending=True)

# Then deduplicate (keeps first occurrence)
df = df.unique(subset=["id"], keep="first")
```

### "Manifest hash doesn't match after re-run"

Non-deterministic elements in your pipeline:
1. `datetime.now()` varies between runs
2. Random operations without seeds
3. Floating point operations with different order

Fix: Use a fixed timestamp from the checkpoint and seed all random operations.

### "Version snapshot hash changes each time"

The store expects the directory contents to be deterministic. Check:
1. Parquet files written with consistent settings
2. No temp files in the directory
3. File modification times aren't included in hash

---

## Stretch Goals (Ungraded)

1. **Multi-language support**: Detect ticket language and add a `language` column
2. **Label quality**: Flag tickets where labels might be incorrect based on heuristics
3. **Incremental updates**: Modify the pipeline to handle appending new tickets to existing splits
4. **Iceberg integration**: Store the dataset as an Iceberg table with time travel
5. **Validation report**: Generate a markdown report summarizing all quality checks
