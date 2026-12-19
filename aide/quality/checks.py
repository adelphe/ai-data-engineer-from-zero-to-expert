"""Data quality check implementations.

Each check validates a specific aspect of data quality. Checks can be
combined in a QualityGate to enforce multiple rules.

The Check protocol defines the interface:
- name: Human-readable identifier for the check
- run(df): Execute the check and return a CheckResult

Built-in checks:
- FreshnessCheck: Data is recent enough
- VolumeCheck: Row count within expected bounds
- SchemaCheck: Columns and types match expectations
- BusinessRuleCheck: Custom Polars expressions evaluate to true
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Protocol

import polars as pl


@dataclass
class CheckResult:
    """Result of running a single check.

    Attributes:
        passed: Whether the check passed
        name: Name of the check that was run
        message: Human-readable description of the result
        details: Additional data about the check (failed rows, counts, etc.)
        failed_rows: Row indices that failed the check (for row-level checks)
    """

    passed: bool
    name: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)
    failed_rows: list[int] | None = None


class Check(Protocol):
    """Protocol for data quality checks.

    All checks must implement this protocol to work with QualityGate.
    """

    @property
    def name(self) -> str:
        """Human-readable name for this check."""
        ...

    def run(self, df: pl.DataFrame) -> CheckResult:
        """Execute the check on a DataFrame.

        Args:
            df: The data to validate

        Returns:
            CheckResult with pass/fail status and details
        """
        ...


class BaseCheck(ABC):
    """Abstract base class for checks with common functionality."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable name for this check."""
        ...

    @abstractmethod
    def run(self, df: pl.DataFrame) -> CheckResult:
        """Execute the check on a DataFrame."""
        ...


class FreshnessCheck(BaseCheck):
    """Check that data is recent enough.

    Verifies that the most recent timestamp in a column is within
    the specified maximum age from now.

    Example:
        >>> check = FreshnessCheck(max_age=timedelta(hours=24), timestamp_col="updated_at")
        >>> result = check.run(df)
        >>> if not result.passed:
        ...     print(f"Data is stale: {result.message}")
    """

    def __init__(
        self,
        max_age: timedelta,
        timestamp_col: str,
        reference_time: datetime | None = None,
    ) -> None:
        """Initialize the freshness check.

        Args:
            max_age: Maximum allowed age for the most recent record
            timestamp_col: Name of the datetime column to check
            reference_time: Time to compare against (default: now)
        """
        self.max_age = max_age
        self.timestamp_col = timestamp_col
        self.reference_time = reference_time

    @property
    def name(self) -> str:
        return f"freshness:{self.timestamp_col}"

    def run(self, df: pl.DataFrame) -> CheckResult:
        """Check if the most recent timestamp is fresh enough."""
        if self.timestamp_col not in df.columns:
            return CheckResult(
                passed=False,
                name=self.name,
                message=f"Column '{self.timestamp_col}' not found in data",
                details={"columns": df.columns},
            )

        if df.is_empty():
            return CheckResult(
                passed=False,
                name=self.name,
                message="DataFrame is empty, cannot check freshness",
                details={"row_count": 0},
            )

        reference = self.reference_time or datetime.now()
        most_recent = df.select(pl.col(self.timestamp_col).max()).item()

        if most_recent is None:
            return CheckResult(
                passed=False,
                name=self.name,
                message=f"All values in '{self.timestamp_col}' are null",
                details={},
            )

        age = reference - most_recent
        passed = age <= self.max_age

        return CheckResult(
            passed=passed,
            name=self.name,
            message=f"Data age: {age}, max allowed: {self.max_age}",
            details={
                "most_recent": most_recent.isoformat()
                if hasattr(most_recent, "isoformat")
                else str(most_recent),
                "reference_time": reference.isoformat(),
                "age_seconds": age.total_seconds(),
                "max_age_seconds": self.max_age.total_seconds(),
            },
        )


class VolumeCheck(BaseCheck):
    """Check that data volume is within expected bounds.

    Verifies that:
    - Row count is at least min_rows
    - If previous_count provided, drop is not more than max_drop_pct

    Example:
        >>> check = VolumeCheck(min_rows=100, max_drop_pct=0.5)
        >>> result = check.run(df, previous_count=200)
    """

    def __init__(
        self,
        min_rows: int = 1,
        max_drop_pct: float | None = None,
        previous_count: int | None = None,
    ) -> None:
        """Initialize the volume check.

        Args:
            min_rows: Minimum number of rows required
            max_drop_pct: Maximum allowed percentage drop from previous count (0.0-1.0)
            previous_count: Previous row count for comparison (can be set later)
        """
        self.min_rows = min_rows
        self.max_drop_pct = max_drop_pct
        self.previous_count = previous_count

    @property
    def name(self) -> str:
        return "volume"

    def run(self, df: pl.DataFrame, previous_count: int | None = None) -> CheckResult:
        """Check if data volume is within bounds."""
        row_count = len(df)
        prev = previous_count or self.previous_count

        # Check minimum rows
        if row_count < self.min_rows:
            return CheckResult(
                passed=False,
                name=self.name,
                message=f"Row count {row_count} is below minimum {self.min_rows}",
                details={
                    "row_count": row_count,
                    "min_rows": self.min_rows,
                },
            )

        # Check percentage drop if we have previous count
        if prev is not None and self.max_drop_pct is not None and prev > 0:
            drop_pct = (prev - row_count) / prev
            if drop_pct > self.max_drop_pct:
                return CheckResult(
                    passed=False,
                    name=self.name,
                    message=f"Row count dropped {drop_pct:.1%}, max allowed {self.max_drop_pct:.1%}",
                    details={
                        "row_count": row_count,
                        "previous_count": prev,
                        "drop_pct": drop_pct,
                        "max_drop_pct": self.max_drop_pct,
                    },
                )

        return CheckResult(
            passed=True,
            name=self.name,
            message=f"Row count {row_count} is within bounds",
            details={
                "row_count": row_count,
                "min_rows": self.min_rows,
                "previous_count": prev,
            },
        )


class SchemaCheck(BaseCheck):
    """Check that data matches expected schema.

    Verifies that required columns exist and have expected types.

    Example:
        >>> check = SchemaCheck({"order_id": pl.Int64, "total": pl.Float64})
        >>> result = check.run(df)
    """

    def __init__(
        self,
        expected_schema: dict[str, pl.DataType],
        allow_extra_columns: bool = True,
    ) -> None:
        """Initialize the schema check.

        Args:
            expected_schema: Mapping of column names to expected Polars types
            allow_extra_columns: If False, fail when extra columns are present
        """
        self.expected_schema = expected_schema
        self.allow_extra_columns = allow_extra_columns

    @property
    def name(self) -> str:
        return "schema"

    def run(self, df: pl.DataFrame) -> CheckResult:
        """Check if data matches expected schema."""
        actual_schema = dict(zip(df.columns, df.dtypes))
        missing_cols = []
        type_mismatches = []

        for col, expected_type in self.expected_schema.items():
            if col not in actual_schema:
                missing_cols.append(col)
            elif actual_schema[col] != expected_type:
                type_mismatches.append(
                    {
                        "column": col,
                        "expected": str(expected_type),
                        "actual": str(actual_schema[col]),
                    }
                )

        extra_cols = []
        if not self.allow_extra_columns:
            extra_cols = [c for c in df.columns if c not in self.expected_schema]

        passed = not missing_cols and not type_mismatches and not extra_cols

        if passed:
            message = "Schema matches expectations"
        else:
            issues = []
            if missing_cols:
                issues.append(f"missing: {missing_cols}")
            if type_mismatches:
                issues.append(f"type mismatches: {type_mismatches}")
            if extra_cols:
                issues.append(f"extra columns: {extra_cols}")
            message = "Schema issues: " + "; ".join(issues)

        return CheckResult(
            passed=passed,
            name=self.name,
            message=message,
            details={
                "missing_columns": missing_cols,
                "type_mismatches": type_mismatches,
                "extra_columns": extra_cols,
            },
        )


class BusinessRuleCheck(BaseCheck):
    """Check that data satisfies a business rule expressed as a Polars expression.

    The expression should evaluate to a boolean Series. Rows where the
    expression is False are considered violations.

    Example:
        >>> # Discount must not exceed 40%
        >>> check = BusinessRuleCheck("discount_cap", pl.col("discount") <= 0.4)
        >>> result = check.run(df)
        >>> print(f"Failed rows: {result.failed_rows}")
    """

    def __init__(
        self,
        name: str,
        expr: pl.Expr,
        description: str | None = None,
    ) -> None:
        """Initialize the business rule check.

        Args:
            name: Human-readable name for this rule
            expr: Polars expression that evaluates to boolean
            description: Optional description of what the rule checks
        """
        self._name = name
        self.expr = expr
        self.description = description or f"Business rule: {name}"

    @property
    def name(self) -> str:
        return f"rule:{self._name}"

    def run(self, df: pl.DataFrame) -> CheckResult:
        """Check if all rows satisfy the business rule."""
        if df.is_empty():
            return CheckResult(
                passed=True,
                name=self.name,
                message="No rows to validate",
                details={"row_count": 0, "violations": 0},
            )

        try:
            # Evaluate the expression
            mask = df.select(self.expr.alias("__check__"))["__check__"]

            # Find violating rows (where expression is False)
            violations = mask.eq(False) | mask.is_null()
            violation_count = violations.sum()
            failed_indices = [i for i, v in enumerate(violations.to_list()) if v]

            passed = violation_count == 0

            return CheckResult(
                passed=passed,
                name=self.name,
                message=f"{self.description}: {violation_count} violations in {len(df)} rows",
                details={
                    "row_count": len(df),
                    "violations": violation_count,
                    "violation_pct": violation_count / len(df) if len(df) > 0 else 0,
                },
                failed_rows=failed_indices if not passed else None,
            )
        except Exception as e:
            return CheckResult(
                passed=False,
                name=self.name,
                message=f"Error evaluating rule: {e}",
                details={"error": str(e)},
            )
