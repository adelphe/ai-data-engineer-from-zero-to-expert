# Defect Catalogue

This document describes the intentional defects injected into the Northpeak Outfitters generated data. These defects are used throughout the course to teach data quality, validation, and monitoring.

## Overview

Defects are injected at a configurable rate (default 2%) when `inject_defects=True`. The specific defect for each record is chosen randomly from the applicable defects for that entity.

## Data Quality Defects

### Duplicates and Near-Duplicates

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| Exact duplicates | Products, Orders | Identical records with same ID | 1.3, 3.3 |
| Near-duplicates | Customers, Tickets | Same entity with minor variations (typos, formatting) | 1.3, 2.3 |

### Encoding Errors

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| UTF-8/Latin-1 mix | Products, Articles | Names with garbled characters from encoding mismatch | 0.2, 1.3 |
| Invalid UTF-8 | Wiki Pages | Byte sequences that aren't valid UTF-8 | 2.3 |

### Schema Drift

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| New fields | Products | Unexpected `new_field` added to some records | 1.4, 3.3 |
| Missing fields | Orders | Required fields occasionally missing | 1.4 |
| Type changes | Metrics | String vs number inconsistencies | 3.7 |

### Volume Anomalies

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| Volume drops | Orders, Tickets | Sudden decrease in record counts | 3.3, G3 |
| Volume spikes | Events | Unexpected bursts of data | 3.6 |

### Business Rule Violations

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| Invalid prices | Products | Negative prices | 1.4 |
| Excessive discounts | Orders | Discounts > 40% | 1.4, 4.9 |
| Delivery before order | Orders | `delivered_at` < `created_at` | 1.4 |
| Future dates | Various | Timestamps in the future | 1.4 |

## Content Defects

### PII-Like Strings

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| SSN patterns | Customers | Social Security Number patterns in notes | 1.3, 4.3 |
| Credit card patterns | Customers | Credit card numbers in notes | 1.3, 4.3 |
| Email in content | Articles | Personal emails embedded in articles | 4.3 |

### Stale Documents

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| Old update dates | Articles, Wiki | `updated_at` more than 2 years old | 3.3, 3.4 |
| Outdated references | Articles | Links to deprecated pages | 3.4 |

### Broken Content

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| Broken HTML | Articles | Unclosed tags, malformed markup | 2.3 |
| Empty chunks | Articles | Empty content (week 9 incident) | 2.4, 3.3, G3 |
| Truncated content | Wiki Pages | Content cut off mid-sentence | 2.3 |

## Security Defects

### Poisoned Documents

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| Injected instructions | Articles | Marketplace listings with hidden prompts (week 20) | 4.4 |
| Malicious metadata | Drive Files | XSS-like content in filenames | 4.4 |

### Cross-Tenant Data

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| Wrong tenant ID | Orders | Records with mismatched tenant identifiers | 4.3 |
| Leaked internal docs | Wiki | Confidential docs with public permissions | 4.3 |

## Sync and Freshness Defects

### Permission Changes

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| HR permission change | Wiki Pages | HR docs incorrectly set to public (week 22) | 4.3, 4.9 |
| Revoked access | Drive Files | Previously accessible files now restricted | 2.2 |

### Source-Side Deletions

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| Soft deletes | Products, Customers | `is_active=False` without cleanup | 2.2 |
| Hard deletes | Wiki Pages | Records that disappear between syncs | 2.2 |

### Late-Arriving Events

| Defect | Entities | Description | Labs |
|--------|----------|-------------|------|
| Out-of-order events | Events | CDC events arriving after their expected time | 3.6 |
| Backfilled data | Orders | Historical records arriving late | 3.6 |

## Timeline of Incidents

The following incidents are built into the generated timeline:

| Week | Incident | Entities Affected | Defect Type |
|------|----------|-------------------|-------------|
| 9 | Help-center template change | Articles | Empty chunks |
| 12 | Embedding model swap | (External) | Dimension mismatch |
| 15 | Supplier feed duplicates | Products | Duplicates |
| 17 | Net margin definition change | Metrics | Business rule change |
| 20 | Poisoned marketplace listing | Articles | Prompt injection |
| 22 | HR drive permission change | Wiki Pages | Permission error |

## Using Defects in Labs

### Detection Labs (L1-L2)

```python
# Example: Finding encoding errors
from aide.clean import find_encoding_issues

issues = find_encoding_issues(df)
assert len(issues) > 0, "Should detect encoding problems"
```

### Validation Labs (L1-L2)

```python
# Example: Business rule validation
from aide.quality import BusinessRuleCheck

check = BusinessRuleCheck(
    "valid_discount",
    pl.col("discount") <= 0.4
)
result = check.run(orders_df)
assert len(result.violations) > 0
```

### Monitoring Labs (L3)

```python
# Example: Drift detection
from aide.drift import DriftDetector

detector = DriftDetector(baseline)
alerts = detector.detect(current_df)
# Should detect schema drift, volume drops, etc.
```

### Security Labs (L4)

```python
# Example: Poisoning detection
from aide.security import detect_injection

poisoned = detect_injection(articles_df)
assert len(poisoned) > 0, "Should detect prompt injection"
```

## Disabling Defects

For testing specific functionality without defect noise:

```bash
# CLI
aide-generate --no-defects

# Environment
export NORTHPEAK_INJECT_DEFECTS=0
```

## Determinism

All defects are deterministic given the same seed. This ensures:
- Reproducible test results
- Consistent learner experience
- Verifiable CI checks

```python
# Same seed = same defects
config1 = GeneratorConfig(seed=42)
config2 = GeneratorConfig(seed=42)
# Both produce identical data with identical defects
```
