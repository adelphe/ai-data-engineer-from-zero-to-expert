# Exercises — Module 1.4

These exercises reinforce quality gate concepts. Complete them after finishing the lab.

---

## Exercise 1: Writing Business Rules (Easy)

Write Polars expressions for these Northpeak business rules:

1. Order total must be positive
2. Quantity must be between 1 and 100
3. Email must contain "@" character
4. Shipping date must be on or after order date

<details>
<summary>Hints</summary>

```python
# 1. Positive total
pl.col("total") > 0

# 2. Quantity range
(pl.col("quantity") >= 1) & (pl.col("quantity") <= 100)

# 3. Email contains @
pl.col("email").str.contains("@")

# 4. Shipping after order
pl.col("shipping_date") >= pl.col("order_date")
```

</details>

---

## Exercise 2: Composing Gates (Easy)

Given this scenario, design a quality gate:

> Northpeak receives daily inventory updates. The data must be:
> - Less than 6 hours old
> - At least 1,000 SKUs
> - No more than 10% drop from yesterday
> - All prices must be positive

Write the code to create this gate.

<details>
<summary>Solution</summary>

```python
from datetime import timedelta
from aide.quality import (
    QualityGate, FreshnessCheck, VolumeCheck, BusinessRuleCheck, FailAction
)
import polars as pl

gate = QualityGate(
    checks=[
        FreshnessCheck(
            max_age=timedelta(hours=6),
            timestamp_col="updated_at"
        ),
        VolumeCheck(
            min_rows=1000,
            max_drop_pct=0.1,
            previous_count=yesterday_count  # from metadata
        ),
        BusinessRuleCheck(
            "positive_prices",
            pl.col("price") > 0,
            "All prices must be positive"
        ),
    ],
    fail_action=FailAction.BLOCK
)
```

</details>

---

## Exercise 3: Debugging a Gate Failure (Medium)

You receive this gate result:

```python
GateResult(
    passed=False,
    failed_checks=[
        CheckResult(
            passed=False,
            name="freshness:updated_at",
            message="Data age: 2 days, 3:14:22, max allowed: 1 day, 0:00:00",
            details={"most_recent": "2024-01-13 10:45:00", "age_seconds": 184462}
        )
    ],
    passed_checks=[
        CheckResult(passed=True, name="volume", ...),
        CheckResult(passed=True, name="rule:positive_prices", ...),
    ]
)
```

Answer these questions:

1. Why did the gate fail?
2. What is the age of the most recent data?
3. What is the maximum allowed age?
4. What would you investigate to fix this?

---

## Exercise 4: Quarantine Analysis (Hard)

Given this quarantine result:

```python
result = gate.run(orders_df)
print(f"Clean: {len(result.clean_df)}")      # 9,847
print(f"Quarantined: {len(result.quarantine_df)}")  # 153
print(result.quarantine_reasons)
# {
#   42: ["rule:discount_cap"],
#   87: ["rule:discount_cap", "rule:delivery_date"],
#   99: ["rule:delivery_date"],
#   ...
# }
```

Write code to:

1. Count how many rows failed each rule
2. Find rows that failed multiple rules
3. Create a summary report

<details>
<summary>Solution</summary>

```python
from collections import Counter

# 1. Count failures per rule
rule_counts = Counter()
for reasons in result.quarantine_reasons.values():
    for rule in reasons:
        rule_counts[rule] += 1

print("Failures per rule:")
for rule, count in rule_counts.most_common():
    print(f"  {rule}: {count}")

# 2. Find rows with multiple failures
multi_failures = {
    row: reasons
    for row, reasons in result.quarantine_reasons.items()
    if len(reasons) > 1
}
print(f"\nRows failing multiple rules: {len(multi_failures)}")

# 3. Summary report
print("\n=== Quarantine Summary ===")
print(f"Total rows: {len(result.clean_df) + len(result.quarantine_df)}")
print(f"Clean rows: {len(result.clean_df)}")
print(f"Quarantined: {len(result.quarantine_df)}")
print(f"Quarantine rate: {len(result.quarantine_df) / (len(result.clean_df) + len(result.quarantine_df)):.2%}")
```

</details>

---

## Solutions

Work through each exercise before checking solutions. The learning happens in the struggle!
