# Quiz — Module 1.4

Answer these questions to check your understanding.

---

## Questions

### 1. Fail-Closed Principle

What does "fail closed" mean in the context of quality gates?

- A) The gate closes automatically after passing
- B) When checks fail or error, block the data rather than let it through
- C) The gate only runs on closed systems
- D) Failed rows are saved to a closed file

<details>
<summary>Answer</summary>

**B) When checks fail or error, block the data rather than let it through**

Fail-closed systems default to the safe action (blocking) when uncertain.

</details>

---

### 2. Freshness Check

A FreshnessCheck with `max_age=timedelta(hours=24)` runs on data where the most recent timestamp is 36 hours ago. What is the result?

- A) `passed=True` because the data exists
- B) `passed=False` because 36 > 24 hours
- C) Error because the data is too old
- D) `passed=True` because it only checks the oldest record

<details>
<summary>Answer</summary>

**B) `passed=False` because 36 > 24 hours**

The check compares the most recent timestamp to the max_age threshold.

</details>

---

### 3. Volume Check

A VolumeCheck has `min_rows=100` and `max_drop_pct=0.5`. Previous count was 1000, current count is 400. Does it pass?

- A) Yes, 400 > 100 so min_rows is satisfied
- B) No, 400 is a 60% drop which exceeds 50%
- C) Yes, any non-zero count passes
- D) No, 400 is less than 1000

<details>
<summary>Answer</summary>

**B) No, 400 is a 60% drop which exceeds 50%**

Drop = (1000-400)/1000 = 60%, which exceeds max_drop_pct of 50%.

</details>

---

### 4. Business Rule Check

What does `failed_rows` contain in a BusinessRuleCheck result?

- A) The actual row data that failed
- B) A count of failed rows
- C) The indices (positions) of rows that violated the rule
- D) The column names that failed

<details>
<summary>Answer</summary>

**C) The indices (positions) of rows that violated the rule**

`failed_rows` is a list of integer indices like `[2, 5, 8]`.

</details>

---

### 5. FailAction.QUARANTINE

When a gate uses `FailAction.QUARANTINE`, what happens to rows that fail a business rule?

- A) They are deleted from the DataFrame
- B) They are moved to quarantine_df, clean rows go to clean_df
- C) The entire batch is blocked
- D) They are logged but not separated

<details>
<summary>Answer</summary>

**B) They are moved to quarantine_df, clean rows go to clean_df**

Quarantine separates good and bad data so processing can continue with clean data.

</details>

---

### 6. Multiple Checks

If a QualityGate has 5 checks and 2 fail, what does `failed_checks` contain?

- A) A boolean `True`
- B) The number 2
- C) A list of 2 CheckResult objects that failed
- D) The names of all 5 checks

<details>
<summary>Answer</summary>

**C) A list of 2 CheckResult objects that failed**

Both passed_checks and failed_checks are lists of CheckResult objects.

</details>

---

### 7. Data Contracts

What is a data contract?

- A) A legal agreement about data usage
- B) A formal specification of expected schema, constraints, freshness, and ownership
- C) A Python class that validates data
- D) An API for data access

<details>
<summary>Answer</summary>

**B) A formal specification of expected schema, constraints, freshness, and ownership**

Data contracts make implicit assumptions explicit and testable.

</details>

---

### 8. Foundation F2

Quality gates primarily support which agent-ready foundation?

- A) F1 Freshness
- B) F2 Data Quality
- C) F4 Access Control
- D) F7 Observability

<details>
<summary>Answer</summary>

**B) F2 Data Quality**

Quality gates ensure data meets quality standards before entering AI systems. (F1 Freshness is also supported through FreshnessCheck.)

</details>

---

## Spaced Review

### SR1: From Module 1.3 (Cleaning)

What's the difference between cleaning and validation?

<details>
<summary>Answer</summary>

**Cleaning** transforms data to fix issues (normalize text, deduplicate, convert types).

**Validation** checks if data meets expectations without changing it. If validation fails, the data is blocked or quarantined — not silently fixed.

Quality gates perform validation. The pipeline from module 1.3 performs cleaning. Typically: clean first, then validate.

</details>

---

### SR2: Looking Ahead

In module 3.3 (Drift Detection), you'll detect when data distributions change over time. How might quality gates integrate with drift detection?

<details>
<summary>Answer</summary>

Quality gates could include drift checks that compare current batch statistics to a baseline:

- Distribution of categorical columns
- Mean/variance of numeric columns
- Embedding centroid distance

If drift exceeds a threshold, the gate could warn or block. This catches silent failures where data is "valid" but has changed in ways that break models.

Module 3.3 covers this in depth.

</details>
