# 1.1 — Data Management for AI

| | |
|---|---|
| **Level** | L1 Beginner |
| **Type** | Build |
| **Time** | 4-5 hours |
| **Prerequisites** | G0 (Data Detective) |
| **Competencies** | C05 (Schema management), C06 (Training data) |
| **Foundations** | F3 (Semantic Clarity), F5 (Lineage) |

## Learning objectives

By the end of this module, you will be able to:

1. **Identify** the purpose of each data zone (raw, bronze, silver, gold) and when data moves between them
2. **Create** a DatasetManifest that captures schema, splits, and provenance for reproducibility
3. **Implement** a leakage-free splitter that prevents group and temporal leakage in train/val/test splits
4. **Document** datasets using dataset cards that make limitations and intended use explicit
5. **Explain** why naming the authoritative source prevents agents from using conflicting definitions

## The problem

Northpeak's data science team built a customer churn model that looked amazing in development: 94% accuracy on the test set. When they deployed it to production, accuracy dropped to 61%. After two weeks of investigation, they found three issues:

1. **Group leakage**: Some customers appeared in both training and test sets. The model had memorized individual customer patterns rather than learning generalizable features. 847 customers (12% of the dataset) leaked across splits.

2. **Temporal leakage**: They trained on data from January-November 2023 and tested on a random sample from the same period. In production, the model had to predict future churn without seeing the future. This isn't magic—it's cheating.

3. **Missing documentation**: Nobody could remember which definition of "churned" they used (no purchase in 30 days? 60 days? Account closed?). Three teams had three different definitions, and nobody documented which one the training data used.

The fix took 6 weeks. The retraining cost €12,000 in compute. The real cost was the missed marketing campaign that relied on the model.

This module teaches you to prevent these failures from the start.

## The concept

### Data zones: The maturity journey

Data doesn't go directly from source systems to AI models. It moves through zones of increasing quality and structure. Think of it like refining raw materials:

```mermaid
flowchart LR
    subgraph Raw["Raw Zone"]
        R1[Exact copy from source]
        R2[No transformations]
        R3[Original formats]
    end

    subgraph Bronze["Bronze Zone"]
        B1[Parsed and typed]
        B2[Deduplicated]
        B3[Basic validation]
    end

    subgraph Silver["Silver Zone"]
        S1[Cleaned]
        S2[Normalized]
        S3[Joined with other sources]
    end

    subgraph Gold["Gold Zone"]
        G1[Feature engineering]
        G2[Aggregations]
        G3[ML-ready splits]
    end

    Raw --> Bronze --> Silver --> Gold
```

**Raw zone**: The untouched archive. Keep exact copies of everything that arrives, in whatever format it came. This is your time machine—you can always go back and reprocess if you discover a bug in your transformations.

**Bronze zone**: The first layer of structure. Parse JSON, decode CSV, detect schemas. Remove exact duplicates. Apply basic validation (is this a valid email format?). Data here is queryable but not clean.

**Silver zone**: Clean and normalized data. Fix encoding issues, standardize formats (all dates as ISO 8601, all currencies as EUR), join data from multiple sources. This is where you build your single source of truth.

**Gold zone**: ML-ready data. Feature engineering, aggregations for model training, properly split datasets with no leakage. Each gold dataset has a manifest and dataset card.

> **Analogy**: Think of data zones like a commercial kitchen. Raw ingredients arrive (raw zone), get washed and prepped (bronze), combined into recipes (silver), and plated for service (gold). You wouldn't serve raw chicken, and you wouldn't train a model on unvalidated data.

### Dataset manifests: The source of truth

A dataset manifest is a JSON file that completely describes a versioned dataset:

```json
{
  "name": "northpeak_churn_v2",
  "version": "2.1.0",
  "created_at": "2024-01-15T10:30:00Z",
  "source_hash": "a1b2c3...",
  "schema": {
    "customer_id": "String",
    "days_since_last_order": "Int64",
    "total_orders": "Int64",
    "churned": "Boolean"
  },
  "splits": {
    "train": {"num_rows": 7000, "content_hash": "d4e5f6..."},
    "val": {"num_rows": 1500, "content_hash": "g7h8i9..."},
    "test": {"num_rows": 1500, "content_hash": "j0k1l2..."}
  },
  "authoritative_source": "warehouse.customers.churn_labels_v2",
  "card": {
    "title": "Northpeak Customer Churn Dataset v2",
    "description": "...",
    "known_limitations": ["Excludes B2B customers", "..."]
  }
}
```

The manifest serves several purposes:

1. **Reproducibility**: The `source_hash` and `content_hash` let you verify that you're using exactly the same data
2. **Schema enforcement**: The schema lets you catch breaking changes before they cause silent failures
3. **Provenance**: `authoritative_source` names the single source of truth for this data
4. **Documentation**: The card explains what this dataset is and isn't suitable for

### Dataset cards: Documentation that travels with data

A dataset card (following [Mitchell et al., 2019](https://arxiv.org/abs/1810.03993)) is human-readable documentation that answers:

- **What is this data?** Title, description, source
- **What are the limitations?** Known biases, gaps, excluded populations
- **What is it for?** Intended use cases
- **What is it NOT for?** Use cases where this data would be inappropriate

Dataset cards prevent the scenario where someone uses a churn dataset trained on consumer customers to predict B2B churn. The card explicitly says "Not suitable for: B2B customer analysis."

### Preventing data leakage

Data leakage is when information from the validation or test set "leaks" into the training set. It makes your metrics look better than they should and causes models to fail in production.

**Group leakage** happens when the same entity appears in multiple splits. If customer C001 has 10 support tickets, and 7 go to training while 3 go to test, your model can memorize C001's patterns. It's not learning to predict—it's learning to look up.

**Temporal leakage** happens when you train on future data to predict the past. If you're predicting whether a customer will churn next month, you can't train on data that includes next month's behavior.

A leakage-free splitter solves both:

```python
from aide.data import LeakageFreeSplitter

splitter = LeakageFreeSplitter()
splits = splitter.split(
    df,
    group_col="customer_id",    # Keep all rows per customer together
    time_col="created_at",      # Split by time: train < val < test
    ratios=(0.7, 0.15, 0.15),
)

# Validation: ensure no customer appears in multiple splits
validation = splitter.validate_no_leakage(splits, group_col="customer_id")
assert validation["valid"], f"Leakage detected: {validation['leaked_groups']}"
```

The splitter works by:
1. Finding the earliest timestamp for each group (customer)
2. Sorting groups by their earliest timestamp
3. Assigning the first 70% of groups to train, next 15% to val, final 15% to test
4. All rows belonging to a group go to that group's assigned split

This ensures that if you're predicting customer behavior, you're always predicting the behavior of customers you haven't seen, based on patterns from earlier customers.

### Naming the authoritative source (F3)

When an agent needs to answer "What is our revenue this quarter?", which table should it use? Northpeak has three tables that could answer this:

- `sales.orders_total` (Sales team, includes pending orders)
- `finance.revenue_recognized` (Finance team, only recognized revenue)
- `analytics.gmv` (Analytics team, gross merchandise value)

These give different numbers. If you don't specify which is authoritative, the agent might use the wrong one—or worse, use different sources for different queries and produce inconsistent answers.

The `authoritative_source` field in the manifest names exactly which table is the source of truth for this dataset. Combined with the semantic layer (Module 3.7), this ensures agents use consistent definitions.

## Build it

### Step 1: Create a DatasetManifest

```python
# solutions/1.1/dataset_manager.py (excerpt)
from datetime import datetime
from pathlib import Path

import polars as pl

from aide.data import (
    DatasetCard,
    DatasetManifest,
    LeakageFreeSplitter,
    create_manifest,
)


def create_ticket_dataset(
    tickets_df: pl.DataFrame,
    output_dir: Path,
    version: str = "1.0.0",
) -> DatasetManifest:
    """Create a leakage-free ticket classification dataset.

    Args:
        tickets_df: DataFrame with support tickets.
        output_dir: Where to save the dataset.
        version: Semantic version for this dataset.

    Returns:
        DatasetManifest describing the created dataset.
    """
    # Step 1: Create the dataset card
    card = DatasetCard(
        title="Northpeak Support Ticket Classification Dataset",
        description=(
            "Support tickets from Northpeak Outfitters customers, "
            "labeled by category for multi-class classification."
        ),
        source="Northpeak CRM system export",
        collection_method="Automated daily export from Zendesk",
        date_range="2023-01-01 to 2024-01-15",
        known_limitations=[
            "Excludes tickets handled by phone (no transcript)",
            "Labels assigned by support agents, not verified",
            "Seasonal patterns may affect generalization",
        ],
        intended_use="Training ticket routing classifiers",
        not_suitable_for="Sentiment analysis (no sentiment labels)",
        contact="data-team@northpeak.example",
        license="Internal use only",
    )

    # Step 2: Split without leakage
    splitter = LeakageFreeSplitter()
    splits = splitter.split(
        tickets_df,
        group_col="customer_id",
        time_col="created_at",
        ratios=(0.7, 0.15, 0.15),
    )

    # Step 3: Validate no leakage
    leakage_check = splitter.validate_no_leakage(splits, "customer_id")
    if not leakage_check["valid"]:
        raise ValueError(f"Data leakage detected: {leakage_check}")

    # Step 4: Create and save manifest
    manifest = create_manifest(
        name="northpeak_tickets_classification",
        version=version,
        df=tickets_df,
        splits=splits,
        card=card,
        output_dir=output_dir,
        authoritative_source="crm.support_tickets",
    )

    return manifest
```

### Step 2: Validate splits have no leakage

```python
def validate_dataset(manifest: DatasetManifest, data_dir: Path) -> dict:
    """Validate a dataset against its manifest.

    Returns:
        Validation results with any errors found.
    """
    results = {"valid": True, "errors": []}

    # Load each split and validate
    for split_name, split_info in manifest.splits.items():
        split_path = data_dir / split_info.file_path

        if not split_path.exists():
            results["valid"] = False
            results["errors"].append(f"Missing split file: {split_path}")
            continue

        df = pl.read_parquet(split_path)

        # Check row count
        if len(df) != split_info.num_rows:
            results["valid"] = False
            results["errors"].append(
                f"{split_name}: expected {split_info.num_rows} rows, got {len(df)}"
            )

        # Check schema
        schema_errors = manifest.validate_schema(df)
        if schema_errors:
            results["valid"] = False
            results["errors"].extend(schema_errors)

    return results
```

## Use it

Generate sample ticket data and create a managed dataset:

```bash
# Generate ticket data
python -c "
from datasets.generators.entities import SupportTicketGenerator
from datasets.generators.config import GeneratorConfig
import json

config = GeneratorConfig(scale='small', seed=42)
customers = [f'CUST-{i:08d}' for i in range(100)]
gen = SupportTicketGenerator(config, customers)

tickets = list(gen.generate())
with open('data/tickets.jsonl', 'w') as f:
    for ticket in tickets:
        f.write(json.dumps(ticket) + '\n')
"

# Run the lab solution
python -m solutions.1.1.dataset_manager

# Inspect the manifest
cat data/gold/tickets_v1/manifest.json | python -m json.tool
```

Expected output:
```json
{
  "name": "northpeak_tickets_classification",
  "version": "1.0.0",
  "splits": {
    "train": {"num_rows": 700, ...},
    "val": {"num_rows": 150, ...},
    "test": {"num_rows": 150, ...}
  },
  "authoritative_source": "crm.support_tickets"
}
```

## Ship it

This module adds to `aide/`:

| File | Purpose |
|------|---------|
| `aide/data/manifest.py` | `DatasetManifest`, `DatasetCard`, `LeakageFreeSplitter` |

**Used by later modules**:
- Module 1.5 uses manifests for version tracking
- Module 2.1 extends splits for feature engineering
- Gate G1 requires a manifest for the final deliverable

## Failure modes & debugging

### F1: Group leakage undetected

**Symptom**: Model performs great in development, fails in production.

**Cause**: Same entity (customer, order) appears in multiple splits. Model memorizes entity-specific patterns.

**Detection**: Call `LeakageFreeSplitter.validate_no_leakage()` before training.

**Foundation broken**: F3 (Semantic Clarity) — unclear what "independent sample" means.

### F2: Temporal leakage

**Symptom**: Model performance degrades over time, even when retrained on "fresh" data.

**Cause**: Training on future data to predict past events. Test set contains events before some training events.

**Detection**: Call `LeakageFreeSplitter.validate_temporal_order()` to verify train < val < test.

**Foundation broken**: F1 (Freshness) — the model's view of time is inconsistent with production.

### F3: Missing authoritative source

**Symptom**: Agent produces inconsistent answers to the same question. "Revenue is €1.2M" vs "Revenue is €1.4M."

**Cause**: Multiple tables define the same metric differently. No `authoritative_source` specified.

**Detection**: Review dataset manifests for missing `authoritative_source`. Build semantic layer (Module 3.7).

**Foundation broken**: F3 (Semantic Clarity) — no single source of truth.

### F4: Schema drift between versions

**Symptom**: Pipeline works with v1.0 of dataset, fails silently with v1.1.

**Cause**: Column renamed, type changed, or new required column added without updating downstream code.

**Detection**: Call `manifest.validate_schema(df)` before processing. Use schema tests (Module 1.4).

**Foundation broken**: F2 (Data Quality) — schema is implicit rather than enforced.

## Going deeper

**Why not random splits?** Random splits are simpler but dangerous for any dataset with structure. If your data has:
- Multiple rows per entity (customers, documents, users): use group-aware splits
- Time-series nature: use temporal splits
- Hierarchical relationships: consider stratified splits

**What about stratification?** The current splitter doesn't stratify by label distribution. For highly imbalanced datasets, you might need to combine temporal splitting with stratification. This is an exercise for the reader (see Exercise 4).

**How does this relate to feature stores?** Feature stores (like Feast) solve a related problem: ensuring that the features used in training match those used in inference. Dataset manifests focus on the training data itself; feature stores focus on point-in-time correct feature retrieval.

## Lab

See [LAB.md](LAB.md) for the hands-on exercise: create a leakage-free ticket classification dataset with manifest and dataset card.

```bash
make lab M=1.1          # Run the lab
make grade M=1.1        # Check your solution
make hint M=1.1 N=1     # Get a hint if stuck
make checkpoint M=1.1   # Install solution to continue
```

## Exercises

See [exercises.md](exercises.md) for additional practice.

## Check yourself

See [quiz.md](quiz.md) for self-assessment questions.

## Key terms

| Term | What people say | Precise definition |
|------|----------------|-------------------|
| Data leakage | "The model is cheating" | Information from validation/test sets influencing training, causing inflated metrics |
| Group leakage | "Same customer in train and test" | Multiple records from the same entity appearing in different splits |
| Temporal leakage | "Training on the future" | Training data includes information chronologically after test data |
| Dataset manifest | "The metadata file" | JSON document capturing schema, splits, hashes, and provenance for a versioned dataset |
| Dataset card | "Documentation for the dataset" | Human-readable description of a dataset's purpose, limitations, and intended use |
| Authoritative source | "The source of truth" | The single designated table/system that provides the official definition of a metric or entity |

## Further reading

1. Mitchell et al. (2019). ["Model Cards for Model Reporting"](https://arxiv.org/abs/1810.03993) — The original paper on model cards, which inspired dataset cards.

2. Gebru et al. (2021). ["Datasheets for Datasets"](https://arxiv.org/abs/1803.09010) — A framework for documenting datasets in ML.

3. Shankar et al. (2022). ["Operationalizing Machine Learning: An Interview Study"](https://arxiv.org/abs/2209.09125) — Real-world challenges in ML data management.

4. Polyzotis et al. (2018). ["Data Management Challenges in Production Machine Learning"](https://dl.acm.org/doi/10.1145/3183713.3190530) — Google's experience with ML data management.

5. DVC Documentation. ["Data Versioning"](https://dvc.org/doc/use-cases/versioning-data-and-models) — How DVC implements version control for data.
