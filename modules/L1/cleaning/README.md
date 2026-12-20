# 1.3 — Cleaning & Transformation

| | |
|---|---|
| **Level** | L1 Beginner |
| **Type** | Build |
| **Time** | 5-6 hours |
| **Prerequisites** | 1.2 (Ingestion) |
| **Competencies** | C02 (Data cleaning) |
| **Foundations** | F2 (Data Quality) |

## Learning objectives

By the end of this module, you will be able to:

1. **Normalize** text using Unicode forms and whitespace handling
2. **Deduplicate** data using exact matching and key-based resolution
3. **Detect** common PII patterns (email, phone, SSN, credit cards)
4. **Redact** PII from text columns in a DataFrame
5. **Measure** cleaning effectiveness with dedup rate and redaction counts

## The problem

Northpeak's ML team trained a support ticket classifier on 50,000 tickets. The model worked well—until they deployed it and customers started seeing their own ticket data in the model's suggestions. The training data contained customer email addresses and phone numbers that the model had memorized.

Investigation revealed:
- 2,847 tickets contained email addresses in free-text fields
- 1,203 tickets contained phone numbers
- 89 tickets contained what looked like credit card numbers
- Nobody had checked for PII before training

The model was pulled from production. The team spent two weeks manually auditing the training data and implementing PII detection. The incident cost €45,000 in emergency consulting fees and delayed the launch by a month.

This module teaches you to clean data systematically before it reaches your models.

## The concept

### Text normalization: Making text consistent

The same word can be represented many ways in Unicode:

```python
# These look identical but aren't equal
s1 = "café"           # precomposed é (U+00E9)
s2 = "café"           # e + combining acute (U+0065 U+0301)
print(s1 == s2)       # False!
print(len(s1), len(s2))  # 4, 5
```

**Unicode normalization** converts text to a consistent form:

| Form | Description | Use case |
|------|-------------|----------|
| NFC | Canonical composition (compact) | Storage, display |
| NFD | Canonical decomposition | Accent removal |
| NFKC | Compatibility composition | Search, dedup |
| NFKD | Compatibility decomposition | Full normalization |

**Whitespace normalization** handles:
- Multiple spaces → single space
- Tabs, newlines → spaces
- Leading/trailing whitespace

```python
from aide.clean import normalize_text, NormalizationConfig

config = NormalizationConfig(
    unicode_form="NFKC",
    lowercase=True,
    collapse_whitespace=True,
)

# Consistent representation
normalize_text("  CAFÉ   Résumé  ", config)  # "café résumé"
```

### Deduplication: One record, one truth

Duplicates corrupt your data:
- Inflated counts and metrics
- Model training bias (memorization)
- Wasted storage and compute

```mermaid
flowchart LR
    subgraph Input["Raw Data"]
        A[Customer A - Order 1]
        B[Customer A - Order 1 duplicate]
        C[Customer A - Order 1 duplicate]
        D[Customer B - Order 2]
    end

    subgraph Dedup["After Dedup"]
        E[Customer A - Order 1]
        F[Customer B - Order 2]
    end

    Input --> |Exact dedup| Dedup
```

**Exact deduplication** removes rows with identical values in specified columns:

```python
from aide.clean import deduplicate_exact

result = deduplicate_exact(df, subset=["customer_id", "order_id"])
print(f"Removed {result.duplicates_removed} duplicates")
print(f"Dedup rate: {result.dedup_rate:.1f}%")
```

**Key-based deduplication** handles conflicts when rows share a key but differ in other columns:

```python
from aide.clean import deduplicate_by_key

# Keep most recent order per customer
result = deduplicate_by_key(
    df,
    key_columns=["customer_id"],
    sort_columns=["order_date"],
    sort_descending=True,  # Keep latest
)
```

### PII detection and redaction

**Personally Identifiable Information (PII)** must be removed before ML training:

| PII Type | Example | Risk |
|----------|---------|------|
| Email | john@example.com | Identity exposure |
| Phone | 555-123-4567 | Contact exposure |
| SSN | 123-45-6789 | Identity theft |
| Credit Card | 4111-1111-1111-1111 | Financial fraud |

```python
from aide.clean import detect_pii, redact_pii, PIIType

# Detect
text = "Call me at 555-123-4567 or email john@example.com"
matches = detect_pii(text)
# [PIIMatch(type=PHONE, ...), PIIMatch(type=EMAIL, ...)]

# Redact
redacted, _ = redact_pii(text)
# "Call me at [PHONE] or email [EMAIL]"
```

## Build it

### Step 1: Normalize text

```python
# aide/clean/normalize.py (excerpt)
from aide.clean import normalize_text, NormalizationConfig

config = NormalizationConfig(
    unicode_form="NFKC",
    lowercase=True,
    strip_whitespace=True,
    collapse_whitespace=True,
    remove_control_chars=True,
)

def normalize_ticket_text(text: str) -> str:
    """Normalize ticket text for processing."""
    return normalize_text(text, config)
```

### Step 2: Deduplicate records

```python
# Exact deduplication
from aide.clean import deduplicate_exact, deduplicate_by_key

def deduplicate_tickets(df: pl.DataFrame) -> pl.DataFrame:
    """Remove duplicate tickets, keeping most recent."""
    result = deduplicate_by_key(
        df,
        key_columns=["id"],
        sort_columns=["updated_at"],
        sort_descending=True,
    )

    if result.duplicates_removed > 0:
        print(f"Removed {result.duplicates_removed} duplicates")
        print(f"Duplicate IDs: {result.duplicate_keys[:5]}...")

    return result.deduplicated
```

### Step 3: Detect and redact PII

```python
from aide.clean import redact_dataframe, RedactionConfig, PIIType

config = RedactionConfig(
    types_to_redact={PIIType.EMAIL, PIIType.PHONE, PIIType.SSN},
    replacement_format="type",  # [EMAIL], [PHONE], etc.
    min_confidence=0.7,
)

def redact_ticket_pii(df: pl.DataFrame) -> pl.DataFrame:
    """Redact PII from ticket text fields."""
    text_columns = ["subject", "body"]
    redacted_df, counts = redact_dataframe(df, text_columns, config)

    total = sum(counts.values())
    if total > 0:
        print(f"Redacted {total} PII instances")
        for col, count in counts.items():
            if count > 0:
                print(f"  {col}: {count}")

    return redacted_df
```

## Use it

```bash
# Generate test data with PII
python modules/L1/cleaning/lab/generate_data.py

# Run the cleaning pipeline
python modules/L1/cleaning/lab/cleaner.py

# Check results
python -c "
import polars as pl
df = pl.read_parquet('data/silver/tickets/cleaned.parquet')
print(f'Rows: {len(df)}')
# Verify no PII remains
from aide.clean import detect_pii
for text in df['body'][:10].to_list():
    matches = detect_pii(text)
    assert len(matches) == 0, f'Found PII: {matches}'
print('No PII detected in sample')
"
```

## Ship it

This module adds to `aide/`:

| File | Purpose |
|------|---------|
| `aide/clean/__init__.py` | Package exports |
| `aide/clean/normalize.py` | Unicode and whitespace normalization |
| `aide/clean/dedup.py` | Deduplication utilities |
| `aide/clean/pii.py` | PII detection and redaction |

**Used by later modules**:
- Module 1.4 uses cleaning as a data quality check
- Module 2.3 extends for document cleaning
- Gate G1 requires PII-free training data

## Failure modes & debugging

### F1: Unicode comparison failures

**Symptom**: Exact match dedup misses visually identical records.

**Cause**: Different Unicode representations of same characters.

**Detection**: Normalize before comparing. Check `len()` of visually identical strings.

**Foundation broken**: F2 (Data Quality) — duplicates remain in data.

### F2: PII leaks into training data

**Symptom**: Model generates or memorizes personal data.

**Cause**: PII not detected or redacted before training.

**Detection**: Run PII detection on training data before use. Sample outputs for PII patterns.

**Foundation broken**: F4 (Access Control) — private data exposed.

### F3: Over-aggressive deduplication

**Symptom**: Lost legitimate records. Incorrect counts.

**Cause**: Dedup key too broad (e.g., just customer_id removes all but one order).

**Detection**: Review `duplicate_keys` in DedupResult. Spot-check removed records.

**Foundation broken**: F2 (Data Quality) — data is incomplete.

### F4: False positive PII detection

**Symptom**: Non-PII text redacted. Order numbers, product codes masked.

**Cause**: Overly broad regex patterns. Low confidence threshold.

**Detection**: Review redactions with low confidence. Tune `min_confidence`.

**Foundation broken**: F2 (Data Quality) — legitimate data corrupted.

## Going deeper

**Production PII detection**: This module uses regex patterns for education. Production systems should use:
- [Microsoft Presidio](https://github.com/microsoft/presidio) — open source, ML-based
- [Google Cloud DLP](https://cloud.google.com/dlp) — managed service
- [AWS Macie](https://aws.amazon.com/macie/) — AWS native

**Near-duplicate detection**: Beyond exact dedup, consider:
- Fuzzy matching (edit distance, Jaccard similarity)
- MinHash / LSH for scalable near-dedup
- Embedding-based similarity (covered in Module 2.5)

## Lab

See [LAB.md](LAB.md) for the hands-on exercise: build a cleaning pipeline that normalizes, deduplicates, and redacts PII.

```bash
make lab M=1.3
make grade M=1.3
make hint M=1.3 N=1
make checkpoint M=1.3
```

## Exercises

See [exercises.md](exercises.md) for additional practice.

## Check yourself

See [quiz.md](quiz.md) for self-assessment questions.

## Key terms

| Term | What people say | Precise definition |
|------|----------------|-------------------|
| Normalization | "Make it consistent" | Converting data to a standard form for comparison and processing |
| Unicode normalization | "Fix the encoding" | Converting Unicode text to a canonical representation (NFC, NFD, NFKC, NFKD) |
| Deduplication | "Remove duplicates" | Identifying and removing redundant records based on specified criteria |
| PII | "Personal data" | Personally Identifiable Information that can identify an individual |
| Redaction | "Mask sensitive data" | Replacing PII with placeholder text while preserving data structure |
| Dedup rate | "How many were duplicates" | Percentage of original records that were removed as duplicates |

## Further reading

1. Unicode Consortium. ["UAX #15: Unicode Normalization Forms"](https://unicode.org/reports/tr15/) — Official specification for Unicode normalization.

2. Microsoft. ["Presidio Documentation"](https://microsoft.github.io/presidio/) — Production-grade PII detection library.

3. GDPR.eu. ["What is Personal Data?"](https://gdpr.eu/eu-gdpr-personal-data/) — Legal definition of PII under GDPR.

4. Raghavan et al. (2007). ["Detecting Near-Duplicates for Web Crawling"](https://dl.acm.org/doi/10.1145/1242572.1242592) — SimHash algorithm for scalable near-dedup.

5. Leskovec et al. (2020). "Mining of Massive Datasets", Chapter 3: Finding Similar Items — LSH and MinHash theory.
