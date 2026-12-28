# Lab 2.1: Point-in-Time Features & Training Data Builder

Build a feature pipeline that creates leakage-free training data for NorthPeak's ticket classifier.

## Context

NorthPeak wants to fine-tune an LLM to classify support tickets. You have:

1. **Tickets**: Support tickets with timestamps and labels from multiple raters
2. **Customer features**: Historical customer metrics computed at various times
3. **Resolution data**: How tickets were resolved (for creating preference pairs)

Your job is to create a validated training dataset that:
- Uses only point-in-time correct features
- Has measured label quality
- Exports to SFT and DPO formats

## Tasks

### Task 1: Generate the Data (10 points)

Create a `generate_data.py` script that generates:
- 500 tickets with timestamps over 6 months
- 1000 customer feature snapshots (computed at different times)
- Labels from 3 raters for each ticket
- Resolution responses (good and bad versions) for DPO

Use the Northpeak generators with seed=42 for reproducibility.

### Task 2: Point-in-Time Feature Join (25 points)

Implement `feature_pipeline.py` with a function:

```python
def create_training_features(
    tickets: pl.DataFrame,
    customer_features: pl.DataFrame,
    max_lookback_days: int = 30,
) -> pl.DataFrame:
    """
    Join tickets with customer features using point-in-time semantics.

    Returns tickets enriched with the most recent customer features
    that were available at ticket creation time.
    """
```

Requirements:
- Use `PointInTimeJoin` from `aide.features`
- Respect the max_lookback parameter
- Return validation results
- Handle tickets with no matching features (should have null feature values)

### Task 3: Label Quality Analysis (20 points)

Implement a function that analyzes rater agreement:

```python
def analyze_label_quality(
    labels_df: pl.DataFrame,
    rater_columns: list[str],
) -> LabelQualityReport:
    """
    Analyze inter-rater agreement and class distribution.

    Returns a report with:
    - Pairwise Cohen's Kappa
    - Average Kappa
    - Class distribution
    - Quality recommendations
    """
```

Requirements:
- Compute Cohen's Kappa for all rater pairs
- Identify raters who disagree with others
- Report class imbalance if present
- Generate actionable recommendations

### Task 4: Consensus Labels (15 points)

Implement majority voting with tie-breaking:

```python
def compute_consensus_labels(
    labels_df: pl.DataFrame,
    rater_columns: list[str],
    min_agreement: int = 2,
) -> pl.DataFrame:
    """
    Compute consensus labels using majority vote.

    Args:
        labels_df: DataFrame with item_id and rater columns
        rater_columns: Columns containing rater labels
        min_agreement: Minimum raters that must agree

    Returns:
        DataFrame with item_id, consensus_label, agreement_count, is_ambiguous
    """
```

Requirements:
- Majority vote determines label
- Tie-break alphabetically
- Flag ambiguous cases (agreement < min_agreement)
- Include agreement count

### Task 5: Build SFT Dataset (15 points)

Create the supervised fine-tuning dataset:

```python
def build_sft_dataset(
    tickets_with_features: pl.DataFrame,
    consensus_labels: pl.DataFrame,
    output_path: Path,
) -> SFTExport:
    """
    Build and validate an SFT dataset for ticket classification.

    Format each example as:
    - Prompt: ticket subject + body + customer features
    - Completion: classification with confidence

    Validate and export to JSONL.
    """
```

Requirements:
- Include relevant customer features in the prompt
- Use chat format with system prompt
- Validate all examples
- Export with metadata

### Task 6: Build DPO Dataset (15 points)

Create preference pairs from resolution data:

```python
def build_dpo_dataset(
    resolutions: pl.DataFrame,
    output_path: Path,
) -> DPOExport:
    """
    Build preference pairs for DPO training.

    Each resolution has:
    - query: customer question
    - good_response: helpful, complete response
    - bad_response: unhelpful or incomplete response

    Create validated DPO examples.
    """
```

Requirements:
- Validate chosen != rejected
- Include source metadata
- Export with content hash

## Acceptance Criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Data generation is reproducible | `test_data_generation` | 10 |
| PIT join returns correct features | `test_pit_join_correctness` | 10 |
| PIT join respects max_lookback | `test_pit_join_lookback` | 5 |
| PIT join handles missing features | `test_pit_join_missing` | 5 |
| PIT join validates no leakage | `test_pit_join_no_leakage` | 5 |
| Label quality computes Kappa | `test_label_quality_kappa` | 10 |
| Label quality identifies issues | `test_label_quality_issues` | 10 |
| Consensus handles majority vote | `test_consensus_majority` | 10 |
| Consensus handles ties | `test_consensus_ties` | 5 |
| SFT dataset validates examples | `test_sft_validation` | 10 |
| SFT dataset exports correctly | `test_sft_export` | 5 |
| DPO dataset validates pairs | `test_dpo_validation` | 10 |
| DPO dataset exports correctly | `test_dpo_export` | 5 |
| **Total** | | **100** |

## How to Run

```bash
# Generate test data
python -m lab.generate_data

# Run your solution
python -m lab.feature_pipeline

# Grade your work
pytest lab/tests/ -v

# Or use make
make grade M=2.1
```

## Common Errors

| Error | Meaning | Fix |
|-------|---------|-----|
| `Leakage detected: N rows` | Features from after ticket creation | Check join logic, ensure feature_time <= event_time |
| `Empty completion` | SFT example has empty output | Filter examples without labels |
| `Chosen and rejected identical` | DPO pair has same response | Ensure good_response != bad_response |
| `Low Kappa warning` | Raters disagree too much | Expected in some cases; flag for review |

## Stretch Goals (Ungraded)

1. **Fleiss' Kappa**: Extend to handle 3+ raters properly
2. **Confidence calibration**: Add confidence scores to SFT outputs based on agreement
3. **Active learning**: Identify tickets that would benefit from additional labeling
4. **Sliding window features**: Add features over different time windows (7d, 30d, 90d)
