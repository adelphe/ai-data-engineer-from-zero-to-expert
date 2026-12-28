# 2.1 — Features & Training Data

**Level:** L2 Intermediate | **Type:** Build | **Time:** 5–6 hours | **Prereqs:** G1 | **Competencies:** C06 | **Foundations:** F2, F3

## Learning Objectives

By the end of this module, you will be able to:

1. **Identify** temporal leakage in feature engineering pipelines
2. **Implement** point-in-time joins to prevent data leakage
3. **Measure** label quality using Cohen's Kappa and interpret the results
4. **Analyze** class balance and its impact on model training
5. **Build** validated SFT and DPO datasets for LLM fine-tuning

## The Problem

**The story:** NorthPeak's ML team built a ticket routing classifier with 94% accuracy in development. After deployment, accuracy dropped to 71%. Investigation revealed the culprit: **temporal leakage**.

The training pipeline computed features like "average resolution time for this customer" using all historical data—including tickets resolved *after* the ticket being classified. The model learned patterns it couldn't use in production because it couldn't see the future.

The fix required rebuilding the entire feature pipeline with point-in-time correctness, losing 3 weeks of work and delaying the product launch. Similar issues plagued their fine-tuning datasets: poor label quality (raters disagreed on 30% of examples) and severe class imbalance (10:1 ratio for some categories) led to a model that only predicted common categories.

**The cost:**
- 3 weeks engineering time to rebuild the pipeline
- €15,000 in wasted compute for training on leaked data
- Delayed product launch affecting projected revenue
- Loss of stakeholder trust ("ML models don't work")

## The Concept

### Point-in-Time Correctness

When creating features for ML, every value must be computed using only information available at prediction time. This seems obvious but is easy to violate:

```
Timeline of ticket T1 (created Jan 15):
─────────────────────────────────────────────
Jan 1       Jan 10      Jan 15      Feb 1
  │            │           │          │
  └─ Customer  └─ Feature  └─ T1      └─ Feature
     feature      computed    created    computed
     computed     (can use)             (CANNOT use!)
```

A **point-in-time join** ensures that for each event (ticket), we only retrieve features computed *before* that event's timestamp.

```mermaid
flowchart LR
    subgraph Events["Events (Tickets)"]
        E1["T1: Jan 15"]
        E2["T2: Feb 20"]
    end

    subgraph Features["Customer Features"]
        F1["Jan 1: avg_hours=24.5"]
        F2["Jan 10: avg_hours=20.3"]
        F3["Feb 1: avg_hours=18.1"]
    end

    E1 -->|"Uses Jan 10"| F2
    E2 -->|"Uses Feb 1"| F3

    style F3 fill:#9f9
    style F2 fill:#9f9
    style F1 fill:#ccc
```

### Label Quality: Beyond Accuracy

Training data labels are only as good as the humans who created them. If raters frequently disagree, your model is learning from noise.

**Cohen's Kappa** measures inter-rater agreement while correcting for chance:

```
κ = (observed agreement - chance agreement) / (1 - chance agreement)
```

| Kappa Range | Interpretation | Action Needed |
|-------------|----------------|---------------|
| < 0.20 | Slight | Major guideline revision |
| 0.21–0.40 | Fair | Clearer definitions needed |
| 0.41–0.60 | Moderate | Minor improvements |
| 0.61–0.80 | Substantial | Good quality |
| 0.81–1.00 | Almost perfect | Excellent |

**Example calculation:**

```
Rater Alice:  spam  spam  ham   ham   spam
Rater Bob:    spam  spam  ham   spam  spam

Observed agreement: 4/5 = 0.80
Chance agreement (if both labeled randomly at observed rates):
  P(both say spam) = 0.60 × 0.80 = 0.48
  P(both say ham)  = 0.40 × 0.20 = 0.08
  Chance = 0.56

κ = (0.80 - 0.56) / (1 - 0.56) = 0.55 (Moderate agreement)
```

### Class Balance

Imbalanced classes lead to biased models:

| Scenario | Problem | Mitigation |
|----------|---------|------------|
| 10:1 imbalance | Model ignores minority | Oversample minority, undersample majority |
| 100:1 imbalance | Minority effectively invisible | Class weights, focal loss |
| Multi-class with long tail | Some classes never learned | Minimum examples per class threshold |

### SFT and DPO Datasets

**SFT (Supervised Fine-Tuning)** teaches the model how to respond:

```json
{"prompt": "Classify this ticket: 'Where is my order?'",
 "completion": "Category: shipping_inquiry"}
```

**DPO (Direct Preference Optimization)** teaches which responses are better:

```json
{"prompt": "How do I return an item?",
 "chosen": "To return an item, log into your account...",
 "rejected": "Returns are processed according to policy."}
```

Both require validation:
- No empty prompts or completions
- Reasonable length bounds
- No duplicates (same prompt, different completion)
- Metadata for traceability

## Build It

### Step 1: Point-in-Time Join

The `PointInTimeJoin` class prevents temporal leakage:

```python
from aide.features import PointInTimeJoin, PointInTimeJoinConfig
from datetime import timedelta
import polars as pl

# Events: tickets we want to classify
tickets = pl.DataFrame({
    "ticket_id": ["T001", "T002", "T003"],
    "customer_id": ["C1", "C1", "C2"],
    "created_at": [
        datetime(2024, 1, 15),
        datetime(2024, 2, 20),
        datetime(2024, 3, 1),
    ],
    "subject": ["Order delay", "Refund request", "Size exchange"],
})

# Features: computed at various times
customer_features = pl.DataFrame({
    "customer_id": ["C1", "C1", "C2"],
    "computed_at": [
        datetime(2024, 1, 10),  # Before T001
        datetime(2024, 2, 15),  # Before T002, after T001
        datetime(2024, 2, 1),   # Before T003
    ],
    "avg_resolution_hours": [24.5, 18.2, 12.0],
    "ticket_count": [5, 8, 3],
})

# Configure the join
config = PointInTimeJoinConfig(
    entity_col="customer_id",
    time_col="created_at",
    feature_time_col="computed_at",
    max_lookback=timedelta(days=30),  # Only use recent features
)

pit = PointInTimeJoin(config)
result = pit.join(tickets, customer_features)

# Validate no leakage occurred
validation = pit.validate_no_leakage(
    result,
    time_col="created_at",
    feature_time_matched_col="computed_at_matched",
)
assert validation["valid"], f"Leakage detected: {validation['leakage_rows']} rows"
```

### Step 2: Measure Label Quality

Before building a training set, assess rater agreement:

```python
from aide.features import compute_label_quality, cohens_kappa

# Ratings from multiple annotators
ratings = pl.DataFrame({
    "ticket_id": ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"],
    "alice": ["billing", "shipping", "returns", "billing", "shipping", "returns", "other", "billing"],
    "bob":   ["billing", "shipping", "returns", "shipping", "shipping", "returns", "other", "billing"],
    "carol": ["billing", "shipping", "billing", "billing", "shipping", "returns", "other", "other"],
})

# Compute comprehensive quality report
report = compute_label_quality(ratings, ["alice", "bob", "carol"])

print(f"Average κ: {report.average_kappa:.2f} ({report.agreement_interpretation})")
print(f"Issues: {report.issues}")

# Or compute pairwise kappa directly
kappa_ab = cohens_kappa(
    ratings["alice"].to_list(),
    ratings["bob"].to_list(),
)
print(f"Alice vs Bob: κ = {kappa_ab:.2f}")
```

### Step 3: Analyze Class Distribution

Understand balance before training:

```python
from aide.features import compute_label_distribution

# Assuming we use majority vote as the label
labels = ["billing", "shipping", "returns", "billing", "shipping",
          "returns", "other", "billing"]

dist = compute_label_distribution(labels)

print(f"Classes: {dist['n_classes']}")
print(f"Majority: {dist['majority_class']} ({dist['proportions'][dist['majority_class']]:.1%})")
print(f"Minority: {dist['minority_class']} ({dist['proportions'][dist['minority_class']]:.1%})")
print(f"Imbalance ratio: {dist['imbalance_ratio']:.1f}:1")
print(f"Balanced: {dist['is_balanced']}")
```

### Step 4: Build an SFT Dataset

Create validated training data:

```python
from aide.features import TrainingDataBuilder, TrainingDataConfig
from pathlib import Path

# Configure the builder
config = TrainingDataConfig(
    format="sft",
    output_format="chat",  # OpenAI messages format
    system_prompt="You are a helpful support ticket classifier.",
    min_completion_length=10,
    require_unique_prompts=True,
)

builder = TrainingDataBuilder(config)

# Add examples from your labeled data
for ticket in labeled_tickets:
    builder.add_sft(
        prompt=f"Classify this support ticket:\n\nSubject: {ticket['subject']}\nBody: {ticket['body']}",
        completion=f"Category: {ticket['label']}\nConfidence: high",
        metadata={
            "ticket_id": ticket["id"],
            "labeled_by": ticket["rater"],
            "labeled_at": ticket["labeled_at"],
        },
    )

# Build and validate
export = builder.build()

print(f"Valid examples: {export.validation.valid_examples}")
print(f"Invalid examples: {export.validation.invalid_examples}")

if export.validation.valid:
    export.save(Path("training_data/sft_tickets.jsonl"))
else:
    print("Validation errors:", export.validation.errors[:5])
```

### Step 5: Build a DPO Dataset

For preference learning, you need paired responses:

```python
# Configure for DPO
dpo_config = TrainingDataConfig(
    format="dpo",
    system_prompt="You are a helpful support agent.",
)

dpo_builder = TrainingDataBuilder(dpo_config)

# Add preference pairs
for comparison in preference_data:
    dpo_builder.add_dpo(
        prompt=comparison["query"],
        chosen=comparison["better_response"],
        rejected=comparison["worse_response"],
        metadata={
            "comparison_id": comparison["id"],
            "judge": comparison["human_judge"],
        },
    )

dpo_export = dpo_builder.build()
dpo_export.save(Path("training_data/dpo_responses.jsonl"))
```

## Use It

Run the feature pipeline on NorthPeak ticket data:

```bash
cd modules/L2/features_training_data/lab
python -m solution.feature_pipeline

# Expected output:
# Loading tickets and customer history...
# Loaded 1000 tickets and 2500 feature snapshots
#
# Running point-in-time join...
# ✓ Joined 1000 tickets with features
# ✓ 982 tickets matched (98.2%)
# ✓ No temporal leakage detected
#
# Analyzing label quality...
# ✓ 3 raters, 500 labeled tickets
# ✓ Average κ = 0.72 (substantial agreement)
#
# Building SFT dataset...
# ✓ 487 valid examples (13 filtered for quality)
# ✓ Class distribution: billing=35%, shipping=28%, returns=22%, other=15%
# ✓ Imbalance ratio: 2.3:1 (balanced)
#
# Saved to output/sft_tickets.jsonl
```

## In Industry

Production ML platforms provide sophisticated feature engineering tools:

**Feature Stores** (Feast, Tecton, Databricks Feature Store):
```python
# Feast example - point-in-time retrieval built in
from feast import FeatureStore

store = FeatureStore("feature_repo/")

# Automatically handles point-in-time correctness
training_df = store.get_historical_features(
    entity_df=tickets_df,  # Has entity_id and event_timestamp
    features=["customer_features:avg_resolution_hours"],
).to_df()
```

**Label Quality Tools** (Label Studio, Scale AI, Labelbox):
- Built-in inter-annotator agreement metrics
- Consensus workflows (multiple raters, then resolve disagreements)
- Quality gates that reject batches below Kappa threshold

**Training Data Platforms** (Argilla, Lilac, Cleanlab):
```python
# Cleanlab - automatic quality assessment
import cleanlab

# Find potentially mislabeled examples
issues = cleanlab.find_label_issues(
    labels=training_labels,
    pred_probs=model_predictions,
)
# Returns indices of likely incorrect labels
```

## Ship It

This module adds to `aide/features/`:

| File | Purpose | Used In |
|------|---------|---------|
| `pit_join.py` | Point-in-time joins | 2.1, G2 |
| `labels.py` | Label quality metrics | 2.1, 3.1 |
| `training_data.py` | SFT/DPO builders | 2.1, Capstone |

The feature pipeline pattern—temporal correctness + quality validation + format conversion—applies to any ML training data preparation.

## Failure Modes & Debugging

| Symptom | Likely Cause | Foundation Broken | Fix |
|---------|--------------|-------------------|-----|
| High dev accuracy, low prod accuracy | Temporal leakage | F2 (Data Quality) | Use point-in-time joins |
| Model predicts only majority class | Severe imbalance | F2 | Class weights or resampling |
| Poor model generalization | Low rater agreement | F2 | Improve labeling guidelines |
| Training crashes on some examples | Invalid data | F2 | Validation before training |
| Can't reproduce results | No feature versioning | F5 (Lineage) | Version feature snapshots |

### Debugging Point-in-Time Issues

```python
# Check for leakage after joining
validation = pit.validate_no_leakage(result, "created_at", "computed_at_matched")

if not validation["valid"]:
    print(f"⚠️ {validation['leakage_rows']} rows have future features!")
    for example in validation["leakage_examples"]:
        print(f"  Event: {example['created_at']}, Feature: {example['computed_at_matched']}")
```

### Debugging Label Quality

```python
# Find where raters disagree most
disagreements = ratings.filter(
    (pl.col("alice") != pl.col("bob")) |
    (pl.col("alice") != pl.col("carol"))
)
print(f"Disagreement rate: {len(disagreements) / len(ratings):.1%}")
```

## Going Deeper

**Advanced point-in-time patterns:**
- **Sliding windows**: Features computed over rolling time periods
- **Lag features**: Values from N days ago (not "most recent")
- **Asof joins**: Polars/pandas native support for temporal joins

**Label quality extensions:**
- **Fleiss' Kappa**: For 3+ raters
- **Krippendorff's Alpha**: Handles missing ratings
- **Item Response Theory**: Model both rater and item difficulty

**Training data techniques:**
- **Curriculum learning**: Train on easy examples first
- **Active learning**: Select most informative examples to label
- **Synthetic data augmentation**: Generate variations of rare classes

## Lab

See [LAB.md](LAB.md) for the hands-on exercise.

**Commands:**
```bash
make lab M=2.1      # Run your solution
make grade M=2.1    # Grade your work
make hint M=2.1 N=1 # Get a nudge
```

## Exercises

1. **Debug temporal leakage**: Given a feature pipeline that "looks correct," identify where future information is leaking in.

2. **Improve label quality**: You have ratings from 5 annotators with κ=0.35. Design a process to improve agreement to κ>0.6.

3. **Handle class imbalance**: A dataset has 95% "normal" and 5% "urgent" tickets. What strategies would you use, and what are the tradeoffs?

4. **Design a DPO collection workflow**: How would you collect preference pairs for fine-tuning a customer support assistant? Consider cost, quality, and scalability.

## Check Yourself

1. What is temporal leakage and why does it cause train/prod performance gaps?

2. If two raters agree on 80% of labels for a binary classification task with 50/50 class balance, what is their Cohen's Kappa?

3. Why is Cohen's Kappa preferred over simple agreement percentage?

4. At what Kappa threshold would you consider labels "good enough" for production ML?

5. What information should a training dataset's metadata include for reproducibility?

6. How does a point-in-time join differ from a regular left join?

7. For a 10:1 class imbalance, name two mitigation strategies and when to use each.

8. What's the difference between SFT and DPO training data?

9. Why should training data examples include provenance metadata?

10. What validation checks should you run before using a training dataset?

**Spaced Review (from L1):**

11. How does the `LeakageFreeSplitter` from module 1.1 relate to point-in-time correctness?

12. Why is content hashing (from module 1.5) important for training data versioning?

## Key Terms

| Term | What People Say | Precise Definition |
|------|-----------------|-------------------|
| Point-in-time join | "As-of join," "temporal join" | A join that retrieves the most recent feature values available before each event's timestamp |
| Cohen's Kappa | "Inter-rater reliability," "κ" | Statistic measuring agreement between two raters, corrected for chance agreement |
| Class imbalance | "Skewed classes," "unbalanced data" | Significantly unequal distribution of class labels in training data |
| SFT | "Instruction tuning" | Supervised fine-tuning using prompt-completion pairs |
| DPO | "Preference learning" | Training using pairs of preferred vs non-preferred responses |

## Further Reading

- [Temporal Leakage in ML](https://www.kaggle.com/code/alexisbcook/data-leakage) — Kaggle tutorial on identifying and preventing leakage
- [Cohen's Kappa](https://en.wikipedia.org/wiki/Cohen%27s_kappa) — Statistical foundation and interpretation guidelines
- [Feast Feature Store](https://docs.feast.dev/) — Production feature store with point-in-time joins
- [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) — Original DPO paper
- [Data Quality for ML](https://www.oreilly.com/library/view/reliable-machine-learning/9781098106218/) — O'Reilly book chapter on training data quality
