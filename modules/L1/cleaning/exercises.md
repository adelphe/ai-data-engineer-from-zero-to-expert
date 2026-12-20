# Exercises — Module 1.3

## Exercise 1: Unicode normalization (Beginner)

Given these two strings that look identical:
```python
s1 = "naïve"  # Using precomposed ï
s2 = "naı̈ve"  # Using i + combining diaeresis
```

1. Verify they're not equal: `s1 == s2`
2. Normalize both to NFC and check equality
3. What is `len(s1)` vs `len(s2)` before and after normalization?

## Exercise 2: Dedup strategy (Intermediate)

A table has these records:

| id | customer_id | amount | created_at |
|----|-------------|--------|------------|
| 1 | C001 | 100 | 2024-01-01 |
| 2 | C001 | 150 | 2024-01-15 |
| 3 | C002 | 200 | 2024-01-10 |
| 1 | C001 | 100 | 2024-01-01 |

For each scenario, describe which rows remain:
1. Exact dedup on `["id"]`
2. Exact dedup on `["id", "amount"]`
3. Key dedup on `["customer_id"]`, keeping latest

## Exercise 3: PII detection edge cases (Intermediate)

For each text, predict what PII types will be detected and explain any false positives/negatives:

1. "Order #4111-2222-3333-4444 shipped"
2. "Call extension 1234"
3. "Reference: 123-45-6789"
4. "Email the team at support@northpeak"

## Exercise 4: Custom PII pattern (Advanced)

Northpeak order IDs follow the pattern `ORD-NNNNNNNNNN` (ORD- followed by 10 digits).

Write a custom PII detector that:
1. Detects order IDs in text
2. Returns PIIMatch objects with appropriate confidence
3. Integrates with the existing redact_pii function
