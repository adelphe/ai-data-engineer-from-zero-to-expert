# Lab 1.1 — Leakage-Free Dataset Creation

## Context

You are building a ticket classification system for Northpeak Outfitters. The support team wants to automatically route incoming tickets to the right department based on the ticket content and history.

Previous attempts at building this classifier failed in production because of data leakage: the same customer appeared in both training and test sets, and the model memorized customer-specific patterns rather than learning generalizable features.

Your task is to create a properly managed dataset with:
1. A `DatasetManifest` capturing all metadata
2. Train/val/test splits with no group leakage (by customer)
3. Train/val/test splits with correct temporal ordering
4. A `DatasetCard` documenting the dataset

## Tasks

### Task 1: Load and explore the ticket data (10 points)

Load the generated ticket data and understand its structure.

```python
# TODO: Load tickets from the JSONL file
# TODO: Convert to Polars DataFrame
# TODO: Check the schema and row count
# test_load_tickets checks this
```

### Task 2: Create a DatasetCard (15 points)

Create a `DatasetCard` that documents:
- What the dataset contains
- Known limitations (at least 3)
- Intended use and not suitable for

```python
# TODO: Create a DatasetCard instance
# test_dataset_card_complete checks this
```

### Task 3: Split without group leakage (25 points)

Use `LeakageFreeSplitter` to create train/val/test splits where no customer appears in multiple splits.

```python
# TODO: Create a LeakageFreeSplitter
# TODO: Split the data by customer_id and created_at
# TODO: Use ratios (0.7, 0.15, 0.15)
# test_no_group_leakage checks this
```

### Task 4: Validate temporal ordering (15 points)

Ensure that the training data is chronologically before validation, which is before test.

```python
# TODO: Validate temporal ordering of splits
# test_temporal_order checks this
```

### Task 5: Create the DatasetManifest (20 points)

Create a complete manifest with:
- Schema from the DataFrame
- Split information with content hashes
- The DatasetCard
- Authoritative source set to "crm.support_tickets"

```python
# TODO: Create a DatasetManifest
# TODO: Set authoritative_source
# test_manifest_complete checks this
```

### Task 6: Save and reload (15 points)

Save the manifest to JSON and verify you can reload it with identical content.

```python
# TODO: Save manifest to JSON
# TODO: Reload and verify hashes match
# test_manifest_persistence checks this
```

## Acceptance criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Ticket data loaded correctly | `test_load_tickets` | 10 |
| DatasetCard has all required fields | `test_dataset_card_complete` | 15 |
| No customer appears in multiple splits | `test_no_group_leakage` | 25 |
| Train timestamps < Val < Test | `test_temporal_order` | 15 |
| Manifest has schema, splits, card, source | `test_manifest_complete` | 20 |
| Save/reload preserves all data | `test_manifest_persistence` | 15 |
| **Total** | | **100** |

## How to run

```bash
# Generate test data
python modules/L1/data_management/lab/generate_data.py

# Run your solution
python modules/L1/data_management/lab/dataset_manager.py

# Run tests
make test M=1.1

# Or directly:
pytest modules/L1/data_management/lab/tests/ -v

# Grade your work
make grade M=1.1
```

## Common errors

### "Group column 'customer_id' not found"

Your DataFrame doesn't have a `customer_id` column. Check the column names with `df.columns` - the ticket data uses `customer_id` as the column name.

### "Ratios must sum to 1.0"

The split ratios must add up to exactly 1.0. Use `(0.7, 0.15, 0.15)` not `(0.7, 0.15, 0.14)`.

### "Leakage detected"

Your splits have customers appearing in multiple sets. Make sure you're passing the correct `group_col` to the splitter.

### "Temporal order violation"

Some training data has timestamps after validation or test data. Check that you're using the correct `time_col` and that the splitter is ordering by time correctly.

## Stretch goals (ungraded)

1. **Stratified splits**: Modify the splitter to ensure each split has a similar distribution of ticket labels (priority, status).

2. **Version comparison**: Create a second version of the dataset with a slight schema change, and write a function that compares manifests to detect schema drift.

3. **Visualization**: Create a Polars-based report showing the temporal distribution of tickets across splits.
