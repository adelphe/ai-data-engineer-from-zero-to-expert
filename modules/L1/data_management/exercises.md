# Exercises — Module 1.1

## Exercise 1: Zone identification (Beginner)

For each of the following data artifacts, identify which zone (raw, bronze, silver, gold) it belongs to:

1. A CSV file exported from Salesforce, exactly as downloaded
2. A Parquet file with deduplicated customer records and standardized date formats
3. A JSON file parsed from the raw export with invalid records removed
4. A training dataset split into train/val/test with no leakage

**Expected output**: Zone name and brief justification for each.

## Exercise 2: Leakage detection (Intermediate)

Given this split of support tickets:

| Split | Customer IDs | Date Range |
|-------|-------------|------------|
| Train | C001, C002, C003, C004, C005 | Jan 1 - Mar 31 |
| Val | C003, C006, C007 | Apr 1 - Apr 30 |
| Test | C007, C008, C009, C010 | May 1 - Jun 30 |

1. Identify all instances of group leakage
2. Identify any temporal leakage concerns
3. Propose a corrected split assignment

## Exercise 3: Dataset card critique (Intermediate)

Review this dataset card and identify what's missing or problematic:

```
Title: Customer Data
Description: Customer records from CRM
Source: Database export
```

Write a complete dataset card for the same dataset that includes all required fields.

## Exercise 4: Stratified temporal splitting (Advanced)

The `LeakageFreeSplitter` doesn't ensure label balance across splits. This can be problematic for imbalanced classification tasks.

Design (don't implement) an algorithm that:
- Maintains no group leakage
- Maintains temporal ordering
- Ensures approximate label balance across splits

Describe the tradeoffs in your approach.
