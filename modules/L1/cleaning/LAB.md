# Lab 1.3 — Data Cleaning Pipeline

## Context

You're building the cleaning stage of Northpeak's ticket processing pipeline. Raw tickets arrive with:
- Inconsistent text formatting (extra whitespace, mixed case)
- Duplicate records from multiple sync sources
- Customer PII in free-text fields

Your task is to build a cleaning pipeline that produces ML-ready data.

## Tasks

### Task 1: Normalize text fields (15 points)

Apply text normalization to the subject and body fields.

```python
# TODO: Normalize Unicode to NFKC
# TODO: Collapse whitespace
# TODO: Strip leading/trailing whitespace
# test_normalize_text checks this
```

### Task 2: Exact deduplication (20 points)

Remove exact duplicate tickets based on ticket ID.

```python
# TODO: Use deduplicate_exact with subset=["id"]
# TODO: Return DedupResult
# test_exact_dedup checks this
```

### Task 3: Key-based deduplication (15 points)

When a ticket ID appears multiple times with different data, keep the most recent version.

```python
# TODO: Use deduplicate_by_key with key_columns=["id"]
# TODO: Sort by updated_at descending
# test_key_based_dedup checks this
```

### Task 4: Detect PII (20 points)

Find all PII in the text fields.

```python
# TODO: Detect email, phone, SSN, and credit card
# TODO: Return list of PIIMatch objects
# test_detect_pii checks this
```

### Task 5: Redact PII (20 points)

Replace detected PII with type-based placeholders.

```python
# TODO: Redact PII from subject and body columns
# TODO: Track redaction counts
# test_redact_pii checks this
```

### Task 6: Complete pipeline (10 points)

Combine all steps into a single cleaning function.

```python
# TODO: Normalize -> Deduplicate -> Redact
# TODO: Return cleaned DataFrame and cleaning report
# test_full_pipeline checks this
```

## Acceptance criteria

| Criterion | Test | Points |
|-----------|------|--------|
| Text normalized correctly | `test_normalize_text` | 15 |
| Exact duplicates removed | `test_exact_dedup` | 20 |
| Most recent version kept | `test_key_based_dedup` | 15 |
| All PII types detected | `test_detect_pii` | 20 |
| PII redacted in DataFrame | `test_redact_pii` | 20 |
| Full pipeline works | `test_full_pipeline` | 10 |
| **Total** | | **100** |

## How to run

```bash
# Generate test data
python modules/L1/cleaning/lab/generate_data.py

# Run tests
make test M=1.3
pytest modules/L1/cleaning/lab/tests/ -v

# Grade
make grade M=1.3
```

## Common errors

### "NormalizationConfig has no attribute 'unicode'"

The attribute is `unicode_form`, not `unicode`.

### "Duplicate ID but different dedup counts"

Make sure you're using `deduplicate_by_key` with `sort_descending=True` to keep the most recent.

### "PII not detected"

Check that you're passing the right `types` parameter to `detect_pii`.

## Stretch goals (ungraded)

1. **Language detection**: Add language detection to flag non-English tickets.

2. **Near-duplicate detection**: Implement fuzzy matching to find tickets with similar (but not identical) text.

3. **Custom PII patterns**: Add detection for Northpeak-specific patterns like order IDs (ORD-xxxxxxxx).
