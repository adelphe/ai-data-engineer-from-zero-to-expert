# G1 — Clean Training Set

| Level | Type | Time | Prereqs | Competencies | Foundations |
|-------|------|------|---------|--------------|-------------|
| L1 Gate | Build | 3–4 hours | 1.1–1.5 | C01 (Apply), C02 (Apply), C03 (Apply), C04 (Apply) | F1, F2, F5 |

---

## Learning Objectives

By completing this gate, you demonstrate that you can:

1. **Build** an end-to-end data pipeline from messy source to clean dataset
2. **Apply** incremental ingestion with checkpoints for resumable processing
3. **Clean** data through normalization, deduplication, and PII detection
4. **Validate** data quality with gates that fail closed on bad batches
5. **Split** data without leakage (group-based and temporal)
6. **Version** datasets for reproducibility with content-addressed storage
7. **Document** datasets with manifests and dataset cards

---

## The Problem

The Northpeak Outfitters support team wants to build a machine learning model to automatically classify incoming tickets by category (shipping, returns, product care, account, etc.). They've exported 18 months of ticket history from the legacy ticketing system into a JSONL dump, but the export is a mess:

- **Duplicates**: The export ran twice for some date ranges
- **Encoding issues**: Some agent notes contain garbled text from copy-paste
- **PII exposure**: Customer emails and phone numbers appear in ticket bodies
- **Missing data**: Some tickets have empty or null fields
- **Data quality issues**: Some priorities don't match the allowed values

The data science team tried to train a model on this data last quarter. The results were disastrous:

- **48% of test tickets came from customers in the training set** — the model memorized customer patterns instead of learning general classification features
- **The "accuracy" of 94% dropped to 61%** when deployed to production on new customers
- **A privacy audit found 3,000 customer emails** in the training data, violating GDPR

Your task is to transform this messy export into a **production-ready training dataset** that is:

1. **Clean**: Deduplicated, normalized, PII-free
2. **Validated**: Quality gates ensure data meets specifications
3. **Leakage-free**: No customer appears in multiple splits
4. **Versioned**: Reproducible and auditable
5. **Documented**: Complete dataset card for downstream users

---

## The Concept

Building a clean training dataset requires integrating all the skills from Level 1:

```mermaid
flowchart LR
    subgraph Input
        RAW[Messy JSONL<br/>Export]
    end

    subgraph Pipeline
        INGEST[1.2 Ingest<br/>Checkpoint + Resume]
        CLEAN[1.3 Clean<br/>Normalize + Dedup + PII]
        VALIDATE[1.4 Validate<br/>Quality Gate]
        SPLIT[1.1 Split<br/>Leakage-Free]
        VERSION[1.5 Version<br/>Content-Addressed]
    end

    subgraph Output
        DATASET[Clean Dataset<br/>train/val/test]
        MANIFEST[Manifest +<br/>Dataset Card]
    end

    RAW --> INGEST --> CLEAN --> VALIDATE --> SPLIT --> VERSION --> DATASET
    VERSION --> MANIFEST
```

### Why This Matters for AI

Every mistake in this pipeline compounds downstream:

| Pipeline Step | If Skipped | AI Failure Mode |
|---------------|------------|-----------------|
| Deduplication | Same ticket in train + test | Inflated accuracy that crashes in production |
| PII Redaction | Emails in training data | Model memorizes/leaks customer data; GDPR violation |
| Quality Gate | Bad tickets pass through | Model learns from garbage; "garbage in, garbage out" |
| Leakage-Free Split | Same customer in multiple splits | Model memorizes customers, not patterns |
| Versioning | No reproducibility | Cannot audit or reproduce model training |
| Dataset Card | No documentation | Next team doesn't know limitations or proper use |

### The Agent-Ready Foundation Scores

This gate tests three of the seven foundations an AI data engineer must build:

| Foundation | What It Means | How This Gate Tests It |
|------------|---------------|------------------------|
| **F1: Freshness** | Data must be current and timestamped | Pipeline records ingestion timestamps; manifest tracks creation time |
| **F2: Data Quality** | Bad data blocked, not silently passed | Quality gate blocks invalid batches; dedup removes duplicates |
| **F5: Lineage & Auditability** | Know where data came from and how it changed | Version control with content hashes; manifest records source hash |

---

## Build It

### Step 1: Ingest with Checkpoints

Create a resumable ingester that tracks progress line-by-line:

```python
from pathlib import Path
from aide.ingest import Checkpoint, FileIngester, IngestResult

def ingest_tickets(source_path: Path, checkpoint_path: Path) -> IngestResult:
    """Ingest JSONL tickets with checkpoint-based resumption.

    Args:
        source_path: Path to the JSONL file.
        checkpoint_path: Path to store checkpoint state.

    Returns:
        IngestResult with records processed and checkpoint.
    """
    # Load existing checkpoint if resuming
    checkpoint = Checkpoint.load(checkpoint_path) if checkpoint_path.exists() else None

    # Create ingester
    ingester = FileIngester()

    # Ingest with checkpoint
    return ingester.ingest(source_path, checkpoint)
```

### Step 2: Clean the Data

Apply normalization, deduplication, and PII redaction:

```python
from aide.clean import (
    normalize_text,
    deduplicate_by_key,
    detect_pii,
    redact_dataframe,
    NormalizationConfig,
    RedactionConfig,
)
import polars as pl

def clean_tickets(df: pl.DataFrame) -> tuple[pl.DataFrame, dict]:
    """Clean ticket data.

    Returns:
        Tuple of (cleaned DataFrame, cleaning statistics).
    """
    stats = {}

    # Step 1: Normalize text fields
    text_cols = ["subject", "body"]
    config = NormalizationConfig(unicode_form="NFKC", strip_whitespace=True)
    for col in text_cols:
        df = df.with_columns(
            pl.col(col).map_elements(
                lambda x: normalize_text(x, config) if x else x,
                return_dtype=pl.Utf8
            )
        )

    # Step 2: Deduplicate by ID
    original_count = len(df)
    dedup_result = deduplicate_by_key(df, key_col="id")
    df = dedup_result.deduplicated
    stats["duplicates_removed"] = original_count - len(df)

    # Step 3: Detect and redact PII
    pii_cols = ["body", "subject"]
    redaction_config = RedactionConfig(replacement="[REDACTED]")
    df, pii_stats = redact_dataframe(df, pii_cols, redaction_config)
    stats["pii_redactions"] = pii_stats["total_redactions"]

    return df, stats
```

### Step 3: Validate with Quality Gate

Create a gate that blocks bad batches:

```python
from datetime import timedelta
from aide.quality import (
    QualityGate,
    FreshnessCheck,
    VolumeCheck,
    SchemaCheck,
    BusinessRuleCheck,
    FailAction,
)
import polars as pl

def create_ticket_gate() -> QualityGate:
    """Create a quality gate for ticket data.

    The gate fails closed: if any check fails, the batch is blocked.
    """
    checks = [
        # Data must be from last 2 years
        FreshnessCheck(
            max_age=timedelta(days=730),
            timestamp_col="created_at"
        ),

        # Must have at least 100 tickets
        VolumeCheck(min_rows=100, max_drop_pct=0.5),

        # Priority must be valid
        BusinessRuleCheck(
            name="valid_priority",
            expr=pl.col("priority").is_in(["low", "medium", "high", "urgent"])
        ),

        # Subject cannot be empty
        BusinessRuleCheck(
            name="non_empty_subject",
            expr=pl.col("subject").str.len_chars() > 0
        ),
    ]

    return QualityGate(checks, fail_action=FailAction.BLOCK)
```

### Step 4: Split Without Leakage

Use the leakage-free splitter to ensure no customer appears in multiple splits:

```python
from aide.data import LeakageFreeSplitter

def split_tickets(df: pl.DataFrame) -> dict[str, pl.DataFrame]:
    """Split tickets without data leakage.

    Groups by customer_id to prevent the same customer appearing
    in multiple splits. Orders by created_at for temporal validity.
    """
    splitter = LeakageFreeSplitter()

    splits = splitter.split(
        df,
        group_col="customer_id",
        time_col="created_at",
        ratios=(0.7, 0.15, 0.15),
    )

    # Validate no leakage
    validation = splitter.validate_no_leakage(splits, "customer_id")
    if not validation["valid"]:
        raise ValueError(f"Leakage detected: {validation['leaked_groups']}")

    return splits
```

### Step 5: Version the Dataset

Create a reproducible snapshot with content-addressed storage:

```python
from pathlib import Path
from aide.version import ContentAddressedStore

def version_dataset(dataset_dir: Path, store_path: Path) -> str:
    """Create a versioned snapshot of the dataset.

    Returns:
        Content hash of the snapshot.
    """
    store = ContentAddressedStore(store_path)

    # Create snapshot
    snapshot_hash = store.snapshot(dataset_dir)

    return snapshot_hash
```

### Step 6: Create the Manifest

Document the dataset with a manifest and dataset card:

```python
from datetime import datetime
from pathlib import Path
from aide.data import DatasetManifest, DatasetCard, create_manifest
import polars as pl

def create_ticket_manifest(
    df: pl.DataFrame,
    splits: dict[str, pl.DataFrame],
    output_dir: Path,
    source_hash: str,
) -> DatasetManifest:
    """Create a complete manifest for the ticket dataset."""

    card = DatasetCard(
        title="Northpeak Support Ticket Classification Dataset",
        description=(
            "Cleaned and deduplicated support tickets for multi-class "
            "classification. Tickets are categorized by type: shipping, "
            "returns, product care, account, sizing, and warranty."
        ),
        source="Northpeak Legacy Ticketing System Export",
        collection_method="Automated export of resolved tickets from 2023-2024",
        date_range="2023-01 to 2024-06",
        known_limitations=[
            "Ticket bodies have been PII-redacted; some context may be lost",
            "Labels are based on agent tags, not verified ground truth",
            "English-language tickets only",
        ],
        intended_use="Training ticket classification models for auto-routing",
        not_suitable_for="Customer sentiment analysis (PII removed)",
        contact="data-team@northpeak.example.com",
        license="Internal use only",
    )

    return create_manifest(
        name="northpeak-tickets-classification",
        version="1.0.0",
        df=df,
        splits=splits,
        card=card,
        output_dir=output_dir,
        authoritative_source="Northpeak Zendesk Export",
    )
```

---

## Use It

Run the full pipeline:

```bash
# Generate the messy ticket data
python -m modules.L1.G1_clean_training_set.lab.generate_data

# Run your pipeline
python -m modules.L1.G1_clean_training_set.lab.pipeline

# Expected output:
#
# === Clean Training Set Pipeline ===
#
# Step 1: Ingesting tickets...
#   - Source: data/raw/tickets_messy.jsonl
#   - Records ingested: 1,500
#   - Checkpoint saved: data/checkpoints/tickets.json
#
# Step 2: Cleaning data...
#   - Duplicates removed: 47
#   - PII redactions: 156
#   - Rows after cleaning: 1,453
#
# Step 3: Validating quality...
#   - Quality gate: PASSED
#   - All 4 checks passed
#
# Step 4: Splitting data...
#   - Train: 1,017 rows (70%)
#   - Val: 218 rows (15%)
#   - Test: 218 rows (15%)
#   - Leakage check: PASSED (0 leaked groups)
#
# Step 5: Versioning dataset...
#   - Snapshot hash: a3b2c1d4e5f6...
#   - Stored in: data/versions/
#
# Step 6: Creating manifest...
#   - Manifest saved: data/processed/manifest.json
#   - Dataset card saved: data/processed/DATASET_CARD.md
#
# === Pipeline Complete ===
# Output: data/processed/
```

---

## Failure Modes & Debugging

### "Quality gate passed but model still fails"

**Symptom**: Pipeline runs clean, but the trained model performs poorly.

**Cause**: Quality gate checks syntax but not semantics. For example, `priority="medium"` passes validation even if it should be `"high"` based on ticket content.

**Fix**: Add semantic checks in later modules (L3). For now, document this limitation in the dataset card.

**Foundation broken**: F2 (Data Quality) — validation is necessary but not sufficient.

### "Splits have different schemas"

**Symptom**: Train split has 8 columns, test split has 7.

**Cause**: Polars column inference differs between splits if one split has all nulls in a column.

**Fix**: Explicitly define schema before splitting:

```python
schema = {col: df[col].dtype for col in df.columns}
for name, split in splits.items():
    splits[name] = split.cast(schema)
```

**Foundation broken**: F5 (Lineage) — inconsistent schemas break reproducibility.

### "Same ticket appears in train and test"

**Symptom**: Test accuracy is suspiciously high; some ticket IDs appear in both splits.

**Cause**: You split by row index instead of by customer. Each ticket is unique, but the same customer's tickets are in multiple splits.

**Fix**: Always split by the entity that shouldn't leak (customer_id), not by row:

```python
# Wrong: splits by row
df.head(int(len(df) * 0.7))

# Right: splits by customer
splitter.split(df, group_col="customer_id", ...)
```

**Foundation broken**: F2 (Data Quality) — leakage is a data quality issue.

### "Cannot reproduce previous version"

**Symptom**: Re-running the pipeline produces different hashes even with the same input.

**Cause**: Non-deterministic operations (e.g., `datetime.now()` in the data, random sampling without seed).

**Fix**: Pin all timestamps to the checkpoint time and seed all random operations:

```python
import random
random.seed(42)
```

**Foundation broken**: F5 (Lineage) — reproducibility requires determinism.

---

## Going Deeper

### Production Dataset Pipelines

In production, teams use orchestration frameworks to run these pipelines:

- **Prefect/Dagster**: DAG-based orchestration with retry, monitoring, and scheduling
- **dbt**: SQL-based transformations with testing and documentation
- **Great Expectations**: Declarative data quality rules with automatic documentation

These tools add:

1. **Scheduling**: Run pipeline daily/hourly
2. **Monitoring**: Alerts when quality checks fail
3. **Lineage tracking**: Automatic DAG visualization
4. **Versioning integration**: DVC, Delta Lake, Iceberg

You'll learn these in L3 (Module 3.2: Orchestration).

### Schema Registries

For long-lived datasets, teams use schema registries to:

- Track schema changes over time
- Validate compatibility between versions
- Generate documentation automatically

Tools like Apache Avro schemas and Protocol Buffers enforce schema contracts across teams.

### Dataset Marketplaces

Large organizations build internal "data markets" where:

- Teams publish datasets with manifests
- Consumers discover and request access
- Lineage shows downstream dependencies
- Quality metrics are tracked over time

---

## Lab

Your task is to build a complete pipeline that transforms the messy ticket export into a production-ready classification dataset.

**See [LAB.md](LAB.md) for detailed instructions.**

```bash
# Run the lab tests
make lab M=G1

# Check your grade
make grade M=G1

# Get hints if stuck
make hint M=G1 N=1
```

---

## Key Terms

| Term | What people say | Precise definition |
|------|-----------------|-------------------|
| Data leakage | "Information leak" | When information from outside the training distribution contaminates the model |
| Group-based split | "Split by customer" | Ensuring all records for a logical entity stay in one split |
| Dataset card | "Data readme" | Standardized documentation describing a dataset's contents, limitations, and intended use |
| Content-addressed storage | "Git for data" | Storage system where data is retrieved by its content hash, ensuring immutability |
| Quality gate | "Data checkpoint" | Automated validation that blocks bad data from progressing in a pipeline |

---

## Further Reading

- [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) — Gebru et al., the original paper on dataset documentation
- [Data Cascades in High-Stakes AI](https://research.google/pubs/pub49953/) — Google study on how data quality issues compound
- [Leakage in Machine Learning](https://www.kaggle.com/code/alexisbcook/data-leakage) — Kaggle tutorial on preventing data leakage
- [Content-Addressable Storage](https://en.wikipedia.org/wiki/Content-addressable_storage) — Wikipedia overview of CAS principles
