# 1.4 — Data Quality & Contracts

**Level:** L1 Beginner | **Type:** Build | **Time:** 5–6 hours | **Prereqs:** 1.3 Cleaning
**Competencies:** C03 Data quality & validation, C05 Schema management | **Foundations:** F2 Data Quality

---

## Learning Objectives

By the end of this module you will be able to:

1. Implement data contracts using Pydantic and Pandera schemas
2. Build quality gates that block, quarantine, or warn on bad data
3. Write checks for freshness, volume, schema, and business rules
4. Apply the "fail closed" principle to protect AI systems from bad data
5. Debug quality issues using gate results and quarantine reasons

---

## The Problem

It's 2 AM and your phone buzzes. The on-call alert says: "AI recommendations showing products from 2019."

You trace it back: the nightly product sync pulled data from a backup table instead of production. The backup was 5 years stale. Your pipeline didn't notice because it only checked "did we get some rows?" — and it got 50,000 of them. Perfectly valid schema. Zero errors.

By morning, 12,000 customers had seen recommendations for discontinued products. The return rate spiked. Customer support was flooded.

This is a **freshness failure** (F1). The data was correct — just catastrophically outdated. Your pipeline needed a quality gate that asks: "Is this data fresh enough for AI decisions?"

At Northpeak Outfitters, similar incidents have occurred:
- **Volume drop**: A source API rate-limited the sync, returning 10% of usual rows. The model trained on a biased sample.
- **Schema drift**: A supplier changed `price` from cents to dollars. Prices displayed as $0.99 instead of $99.00.
- **Business rule violation**: A discount bug allowed -50% discounts (customers paid 150% of price).

Each incident shared a root cause: **the pipeline assumed the data was good**. Quality gates fix this by explicitly checking assumptions before data enters AI systems.

---

## The Concept

A **quality gate** is a checkpoint in your pipeline that validates data against explicit expectations. If the data fails validation, the gate takes action: block the batch, quarantine bad rows, or warn operators.

### The Fail-Closed Principle

Quality gates follow the **fail-closed** principle: when in doubt, block the data. This is the opposite of fail-open systems that let data through unless explicitly forbidden.

```mermaid
flowchart LR
    subgraph FailOpen["Fail-Open (Dangerous)"]
        FO1[Data arrives] --> FO2{Check passes?}
        FO2 -->|Yes| FO3[Process]
        FO2 -->|No| FO3
        FO2 -->|Error| FO3
    end

    subgraph FailClosed["Fail-Closed (Safe)"]
        FC1[Data arrives] --> FC2{Check passes?}
        FC2 -->|Yes| FC3[Process]
        FC2 -->|No| FC4[Block]
        FC2 -->|Error| FC4
    end
```

### Anatomy of a Quality Check

Each check validates one aspect of data quality:

| Check Type | What It Validates | Example |
|------------|-------------------|---------|
| **Freshness** | Most recent timestamp is within max age | Data ≤ 24 hours old |
| **Volume** | Row count within bounds, no sudden drops | ≥ 100 rows, ≤ 50% drop |
| **Schema** | Columns exist with correct types | `price` is Float64 |
| **Business Rule** | Domain-specific invariants hold | `discount` ≤ 40% |

### Gate Actions

When checks fail, the gate can take three actions:

1. **BLOCK**: Stop the entire batch. Used when any failure is unacceptable.
2. **QUARANTINE**: Remove failing rows, continue with clean data. Used when partial success is better than total failure.
3. **WARN**: Log warnings but process all data. Used for monitoring before enforcing.

```mermaid
flowchart TD
    Data[Incoming Batch] --> Gate{Quality Gate}

    Gate -->|All Pass| Process[Process Data]

    Gate -->|BLOCK| Stop[Stop Pipeline]
    Gate -->|QUARANTINE| Split{Split Data}
    Gate -->|WARN| Log[Log Warning]

    Split --> Clean[Process Clean Rows]
    Split --> Quarantine[Store Failed Rows]

    Log --> ProcessAll[Process All Data]
```

### Data Contracts

A **data contract** is a formal agreement about what data looks like. It specifies:
- Required columns and their types
- Value constraints (ranges, patterns, enums)
- Freshness and volume expectations
- Who owns the data and who to contact when it breaks

Contracts turn implicit assumptions into explicit, testable rules.

---

## Build It

We'll build the `aide.quality` package with checks and gates.

### Step 1: The Check Protocol

All checks implement a common interface:

```python
# aide/quality/checks.py
from dataclasses import dataclass, field
from typing import Any, Protocol

import polars as pl


@dataclass
class CheckResult:
    """Result of running a single check."""
    passed: bool
    name: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)
    failed_rows: list[int] | None = None


class Check(Protocol):
    """Protocol for data quality checks."""

    @property
    def name(self) -> str:
        """Human-readable name for this check."""
        ...

    def run(self, df: pl.DataFrame) -> CheckResult:
        """Execute the check and return a result."""
        ...
```

### Step 2: Freshness Check

The freshness check ensures data is recent enough:

```python
from datetime import datetime, timedelta


class FreshnessCheck:
    """Check that data is recent enough."""

    def __init__(
        self,
        max_age: timedelta,
        timestamp_col: str,
        reference_time: datetime | None = None,
    ) -> None:
        self.max_age = max_age
        self.timestamp_col = timestamp_col
        self.reference_time = reference_time

    @property
    def name(self) -> str:
        return f"freshness:{self.timestamp_col}"

    def run(self, df: pl.DataFrame) -> CheckResult:
        reference = self.reference_time or datetime.now()
        most_recent = df.select(pl.col(self.timestamp_col).max()).item()

        if most_recent is None:
            return CheckResult(
                passed=False,
                name=self.name,
                message=f"No timestamps found in '{self.timestamp_col}'",
            )

        age = reference - most_recent
        passed = age <= self.max_age

        return CheckResult(
            passed=passed,
            name=self.name,
            message=f"Data age: {age}, max allowed: {self.max_age}",
            details={"most_recent": most_recent, "age_seconds": age.total_seconds()},
        )
```

### Step 3: Business Rule Check

Business rules are expressed as Polars expressions:

```python
class BusinessRuleCheck:
    """Check that data satisfies a business rule."""

    def __init__(self, name: str, expr: pl.Expr, description: str | None = None):
        self._name = name
        self.expr = expr
        self.description = description or name

    @property
    def name(self) -> str:
        return f"rule:{self._name}"

    def run(self, df: pl.DataFrame) -> CheckResult:
        # Evaluate the expression (should be boolean)
        mask = df.select(self.expr.alias("__check__"))["__check__"]

        # Find violating rows
        violations = mask.eq(False) | mask.is_null()
        violation_count = violations.sum()
        failed_indices = [i for i, v in enumerate(violations.to_list()) if v]

        return CheckResult(
            passed=violation_count == 0,
            name=self.name,
            message=f"{self.description}: {violation_count} violations",
            details={"violations": violation_count, "row_count": len(df)},
            failed_rows=failed_indices if violation_count > 0 else None,
        )
```

### Step 4: Quality Gate

The gate combines checks and determines the outcome:

```python
from enum import Enum
from dataclasses import dataclass


class FailAction(Enum):
    BLOCK = "block"
    QUARANTINE = "quarantine"
    WARN = "warn"


@dataclass
class GateResult:
    passed: bool
    failed_checks: list[CheckResult]
    passed_checks: list[CheckResult]
    quarantined_rows: list[int] = field(default_factory=list)
    quarantine_reasons: dict[int, list[str]] = field(default_factory=dict)
    clean_df: pl.DataFrame | None = None
    quarantine_df: pl.DataFrame | None = None


class QualityGate:
    """A gate that runs multiple checks on data."""

    def __init__(self, checks: list[Check], fail_action: FailAction = FailAction.BLOCK):
        self.checks = checks
        self.fail_action = fail_action

    def run(self, df: pl.DataFrame) -> GateResult:
        passed_checks = []
        failed_checks = []

        for check in self.checks:
            result = check.run(df)
            if result.passed:
                passed_checks.append(result)
            else:
                failed_checks.append(result)

        if self.fail_action == FailAction.BLOCK:
            return GateResult(
                passed=len(failed_checks) == 0,
                failed_checks=failed_checks,
                passed_checks=passed_checks,
            )
        # ... handle QUARANTINE and WARN ...
```

---

## Use It

Let's use the gate on Northpeak order data.

### Create a Gate

```python
from datetime import timedelta
from aide.quality import (
    QualityGate, FreshnessCheck, VolumeCheck, BusinessRuleCheck, FailAction
)
import polars as pl

# Define checks
checks = [
    FreshnessCheck(
        max_age=timedelta(hours=24),
        timestamp_col="order_date",
    ),
    VolumeCheck(
        min_rows=100,
        max_drop_pct=0.5,
        previous_count=1000,
    ),
    BusinessRuleCheck(
        "discount_cap",
        pl.col("discount") <= 0.4,
        "Discount must not exceed 40%",
    ),
    BusinessRuleCheck(
        "delivery_after_order",
        pl.col("delivery_date") >= pl.col("order_date"),
        "Delivery cannot be before order",
    ),
]

gate = QualityGate(checks, fail_action=FailAction.BLOCK)
```

### Run the Gate

```python
# Load order data
orders = pl.read_parquet("datasets/orders/2024-01.parquet")

# Run the gate
result = gate.run(orders)

if not result.passed:
    print("Gate BLOCKED the batch!")
    for check in result.failed_checks:
        print(f"  Failed: {check.name}")
        print(f"    {check.message}")
        print(f"    Details: {check.details}")
else:
    print("Gate passed - data is clean")
```

### Quarantine Mode

For less critical pipelines, quarantine bad rows instead of blocking:

```python
gate = QualityGate(checks, fail_action=FailAction.QUARANTINE)
result = gate.run(orders)

print(f"Clean rows: {len(result.clean_df)}")
print(f"Quarantined rows: {len(result.quarantine_df)}")

# Save quarantined rows for investigation
if len(result.quarantine_df) > 0:
    result.quarantine_df.write_parquet("quarantine/orders_2024-01.parquet")

    # Log reasons
    for row_idx, reasons in result.quarantine_reasons.items():
        print(f"Row {row_idx} failed: {reasons}")
```

---

## Ship It

This module adds `aide.quality` to the toolkit:

```
aide/
└── quality/
    ├── __init__.py      # Package exports
    ├── checks.py        # FreshnessCheck, VolumeCheck, SchemaCheck, BusinessRuleCheck
    └── gate.py          # QualityGate, GateResult, FailAction
```

Future modules build on this:
- **1.5 Versioning**: Version data alongside quality metadata
- **3.3 Drift Detection**: Use quality gates to detect distribution drift
- **3.5 Observability**: Monitor gate pass/fail rates

---

## Failure Modes & Debugging

### Stale data slips through (F1 Freshness)

**Symptom**: AI makes decisions on old data, recommendations are outdated

**Cause**: Missing or misconfigured freshness check; `reference_time` not set correctly

**Detection**: Compare `most_recent` timestamp in check details to current time

**Fix**: Add FreshnessCheck with appropriate `max_age`; ensure `timestamp_col` exists and is populated

**Foundation broken**: F1 (Freshness) — the pipeline can't guarantee data currency

### Volume anomaly not caught (F2 Data Quality)

**Symptom**: Model trained on biased sample from incomplete sync

**Cause**: `previous_count` not provided; `max_drop_pct` too lenient

**Detection**: Track row counts over time; compare to historical baseline

**Fix**: Store previous counts in a metadata table; alert on drops > 20%

**Foundation broken**: F2 (Data Quality) — completeness not validated

### Business rule check always passes (F2)

**Symptom**: Invalid data (e.g., negative discounts) enters the system

**Cause**: Polars expression is wrong; column name typo; wrong comparison operator

**Detection**: Write unit tests for the expression with known bad data

**Fix**: Test expressions in isolation before adding to gate; use descriptive check names

**Foundation broken**: F2 (Data Quality) — invariants not enforced

---

## Going Deeper

### Pandera for Schema Validation

Pandera provides a declarative way to define schemas with more complex validation:

```python
import pandera.polars as pa

class OrderSchema(pa.DataFrameModel):
    order_id: int = pa.Field(gt=0)
    total: float = pa.Field(ge=0)
    discount: float = pa.Field(ge=0, le=0.4)

    @pa.check("total")
    def total_matches_items(cls, total: pl.Series, items_sum: pl.Series) -> pl.Series:
        return total.eq(items_sum)

# Validate
OrderSchema.validate(df)
```

### Great Expectations Integration

For enterprise data quality, Great Expectations provides a comprehensive framework with data docs, profiling, and cloud integrations:

```python
import great_expectations as gx

context = gx.get_context()
validator = context.sources.pandas_default.read_dataframe(df)

validator.expect_column_values_to_not_be_null("order_id")
validator.expect_column_values_to_be_between("discount", 0, 0.4)
validator.expect_column_pair_values_a_to_be_greater_than_b("delivery_date", "order_date")
```

### Data Contracts in Production

Production data contracts often include:
- SLAs (data arrives by 6 AM, freshness < 1 hour)
- Ownership (team email, Slack channel)
- Change management (how to evolve schemas)
- Lineage (upstream and downstream dependencies)

---

## Lab

See [LAB.md](./LAB.md) for the hands-on exercise.

**Commands**:
- `make lab M=1.4` — Run lab tests
- `make grade M=1.4` — Grade your solution
- `make hint M=1.4 N=1` — Get a hint (tier 1-3)
- `make checkpoint M=1.4` — Install reference code

---

## Exercises

See [exercises.md](./exercises.md) for additional practice.

---

## Check Yourself

See [quiz.md](./quiz.md) for self-assessment questions.

---

## Key Terms

| Term | What people say | Precise definition |
|------|-----------------|-------------------|
| **Quality gate** | "Data validation", "data check" | A checkpoint that validates data against explicit expectations and takes action on failures |
| **Fail closed** | "Block by default", "safe mode" | Design principle where failures result in blocking/stopping rather than allowing potentially bad data |
| **Data contract** | "Schema", "API spec for data" | Formal agreement specifying expected schema, constraints, freshness, volume, and ownership |
| **Quarantine** | "Reject queue", "dead letter" | Separation of rows that fail validation for later investigation while allowing good data to proceed |

---

## Further Reading

1. [Great Expectations Documentation](https://docs.greatexpectations.io/) — Comprehensive data quality framework
2. [Pandera User Guide](https://pandera.readthedocs.io/) — Statistical typing for Pandas/Polars
3. [Data Contracts: Mesh Architecture](https://martinfowler.com/articles/data-mesh-principles.html) — Zhamak Dehghani on treating data as a product
4. [The Data Quality Pyramid](https://www.montecarlodata.com/blog-data-quality-dimensions-and-metrics/) — Monte Carlo's guide to quality dimensions
5. [Pydantic Documentation](https://docs.pydantic.dev/) — Data validation using Python type hints
