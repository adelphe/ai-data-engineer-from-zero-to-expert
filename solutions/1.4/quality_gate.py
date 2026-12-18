"""Solution for Lab 1.4 — Quality Gates.

This is the reference implementation. Do not peek unless you've
tried the lab yourself first!
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any

import polars as pl


@dataclass
class CheckResult:
    """Result of running a single check."""

    passed: bool
    name: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)
    failed_rows: list[int] | None = None


class FailAction(Enum):
    """Action to take when quality checks fail."""

    BLOCK = "block"
    QUARANTINE = "quarantine"
    WARN = "warn"


@dataclass
class GateResult:
    """Result of running a quality gate."""

    passed: bool
    failed_checks: list[CheckResult] = field(default_factory=list)
    passed_checks: list[CheckResult] = field(default_factory=list)
    quarantined_rows: list[int] = field(default_factory=list)
    quarantine_reasons: dict[int, list[str]] = field(default_factory=dict)
    clean_df: pl.DataFrame | None = None
    quarantine_df: pl.DataFrame | None = None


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
        """Check if the most recent timestamp is fresh enough."""
        # Handle missing column
        if self.timestamp_col not in df.columns:
            return CheckResult(
                passed=False,
                name=self.name,
                message=f"Column '{self.timestamp_col}' not found",
                details={"columns": df.columns},
            )

        # Handle empty DataFrame
        if df.is_empty():
            return CheckResult(
                passed=False,
                name=self.name,
                message="DataFrame is empty",
                details={"row_count": 0},
            )

        # Get reference time
        reference = self.reference_time or datetime.now()

        # Get most recent timestamp
        most_recent = df.select(pl.col(self.timestamp_col).max()).item()

        if most_recent is None:
            return CheckResult(
                passed=False,
                name=self.name,
                message=f"All values in '{self.timestamp_col}' are null",
                details={},
            )

        # Calculate age
        age = reference - most_recent
        passed = age <= self.max_age

        return CheckResult(
            passed=passed,
            name=self.name,
            message=f"Data age: {age}, max allowed: {self.max_age}",
            details={
                "most_recent": str(most_recent),
                "age_seconds": age.total_seconds(),
                "max_age_seconds": self.max_age.total_seconds(),
            },
        )


class VolumeCheck:
    """Check that data volume is within expected bounds."""

    def __init__(
        self,
        min_rows: int = 1,
        max_drop_pct: float | None = None,
        previous_count: int | None = None,
    ) -> None:
        self.min_rows = min_rows
        self.max_drop_pct = max_drop_pct
        self.previous_count = previous_count

    @property
    def name(self) -> str:
        return "volume"

    def run(self, df: pl.DataFrame) -> CheckResult:
        """Check if data volume is within bounds."""
        row_count = len(df)

        # Check minimum rows
        if row_count < self.min_rows:
            return CheckResult(
                passed=False,
                name=self.name,
                message=f"Row count {row_count} is below minimum {self.min_rows}",
                details={"row_count": row_count, "min_rows": self.min_rows},
            )

        # Check percentage drop
        if self.previous_count is not None and self.max_drop_pct is not None:
            if self.previous_count > 0:
                drop_pct = (self.previous_count - row_count) / self.previous_count
                if drop_pct > self.max_drop_pct:
                    return CheckResult(
                        passed=False,
                        name=self.name,
                        message=f"Row count dropped {drop_pct:.1%}, max allowed {self.max_drop_pct:.1%}",
                        details={
                            "row_count": row_count,
                            "previous_count": self.previous_count,
                            "drop_pct": drop_pct,
                            "max_drop_pct": self.max_drop_pct,
                        },
                    )

        return CheckResult(
            passed=True,
            name=self.name,
            message=f"Row count {row_count} is within bounds",
            details={"row_count": row_count, "min_rows": self.min_rows},
        )


class BusinessRuleCheck:
    """Check that data satisfies a business rule."""

    def __init__(
        self,
        name: str,
        expr: pl.Expr,
        description: str | None = None,
    ) -> None:
        self._name = name
        self.expr = expr
        self.description = description or f"Business rule: {name}"

    @property
    def name(self) -> str:
        return f"rule:{self._name}"

    def run(self, df: pl.DataFrame) -> CheckResult:
        """Check if all rows satisfy the business rule."""
        # Handle empty DataFrame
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

            # Find violating rows (where expression is False or null)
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


class QualityGate:
    """A gate that runs multiple quality checks on data."""

    def __init__(
        self,
        checks: list,
        fail_action: FailAction = FailAction.BLOCK,
    ) -> None:
        self.checks = checks
        self.fail_action = fail_action

    def run(self, df: pl.DataFrame) -> GateResult:
        """Run all checks on the DataFrame."""
        passed_checks: list[CheckResult] = []
        failed_checks: list[CheckResult] = []

        # Run all checks
        for check in self.checks:
            result = check.run(df)
            if result.passed:
                passed_checks.append(result)
            else:
                failed_checks.append(result)

        # Handle based on fail action
        if self.fail_action == FailAction.BLOCK:
            return GateResult(
                passed=len(failed_checks) == 0,
                failed_checks=failed_checks,
                passed_checks=passed_checks,
            )

        elif self.fail_action == FailAction.QUARANTINE:
            # Collect all failing row indices and their reasons
            quarantine_reasons: dict[int, list[str]] = {}

            for check_result in failed_checks:
                if check_result.failed_rows:
                    for row_idx in check_result.failed_rows:
                        if row_idx not in quarantine_reasons:
                            quarantine_reasons[row_idx] = []
                        quarantine_reasons[row_idx].append(check_result.name)

            quarantined_rows = sorted(quarantine_reasons.keys())

            # Split the dataframe
            if quarantined_rows:
                all_indices = set(range(len(df)))
                clean_indices = sorted(all_indices - set(quarantined_rows))

                clean_df = df[clean_indices] if clean_indices else pl.DataFrame()
                quarantine_df = df[quarantined_rows]
            else:
                clean_df = df
                quarantine_df = pl.DataFrame()

            # Gate passes if we have clean data
            passed = len(clean_df) > 0 or len(failed_checks) == 0

            return GateResult(
                passed=passed,
                failed_checks=failed_checks,
                passed_checks=passed_checks,
                quarantined_rows=quarantined_rows,
                quarantine_reasons=quarantine_reasons,
                clean_df=clean_df,
                quarantine_df=quarantine_df,
            )

        else:  # WARN
            return GateResult(
                passed=True,
                failed_checks=failed_checks,
                passed_checks=passed_checks,
            )
