"""Quality gate implementation for Lab 1.4.

This module contains the classes you need to implement:
- FreshnessCheck: Validates data is recent enough
- VolumeCheck: Validates row count is within bounds
- BusinessRuleCheck: Validates custom business rules
- QualityGate: Combines checks and determines pass/fail

Each class has TODO comments indicating which test verifies it.
"""

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from typing import Any

import polars as pl


# ============================================================================
# Data Classes (provided - no changes needed)
# ============================================================================


@dataclass
class CheckResult:
    """Result of running a single check.

    Attributes:
        passed: Whether the check passed
        name: Name of the check that was run
        message: Human-readable description of the result
        details: Additional data about the check
        failed_rows: Row indices that failed (for row-level checks)
    """

    passed: bool
    name: str
    message: str
    details: dict[str, Any] = field(default_factory=dict)
    failed_rows: list[int] | None = None


class FailAction(Enum):
    """Action to take when quality checks fail."""

    BLOCK = "block"  # Stop processing entirely
    QUARANTINE = "quarantine"  # Separate failing rows
    WARN = "warn"  # Log warning but continue


@dataclass
class GateResult:
    """Result of running a quality gate.

    Attributes:
        passed: Whether the gate passed
        failed_checks: Check results that failed
        passed_checks: Check results that passed
        quarantined_rows: Row indices that were quarantined
        quarantine_reasons: Mapping of row index to check names that failed
        clean_df: DataFrame with quarantined rows removed
        quarantine_df: DataFrame with only quarantined rows
    """

    passed: bool
    failed_checks: list[CheckResult] = field(default_factory=list)
    passed_checks: list[CheckResult] = field(default_factory=list)
    quarantined_rows: list[int] = field(default_factory=list)
    quarantine_reasons: dict[int, list[str]] = field(default_factory=dict)
    clean_df: pl.DataFrame | None = None
    quarantine_df: pl.DataFrame | None = None


# ============================================================================
# Check Classes (implement these)
# ============================================================================


class FreshnessCheck:
    """Check that data is recent enough.

    TODO: Implement this class (test_freshness_blocks_stale, test_freshness_passes_fresh)

    The check should:
    1. Find the most recent timestamp in timestamp_col
    2. Compare it to reference_time (default: now)
    3. Return passed=True only if age <= max_age

    Example:
        >>> check = FreshnessCheck(max_age=timedelta(hours=24), timestamp_col="updated_at")
        >>> result = check.run(df)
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
        """Return the check name."""
        return f"freshness:{self.timestamp_col}"

    def run(self, df: pl.DataFrame) -> CheckResult:
        """Check if the most recent timestamp is fresh enough.

        TODO: Implement this method

        Steps:
        1. Handle edge cases (missing column, empty DataFrame)
        2. Get the most recent timestamp from timestamp_col
        3. Calculate age = reference_time - most_recent
        4. Return CheckResult with passed=(age <= max_age)
        """
        # Your code here
        pass


class VolumeCheck:
    """Check that data volume is within expected bounds.

    TODO: Implement this class (test_volume_blocks_low_count, test_volume_blocks_drop)

    The check should:
    1. Fail if row_count < min_rows
    2. Fail if previous_count is set and drop > max_drop_pct

    Example:
        >>> check = VolumeCheck(min_rows=100, max_drop_pct=0.5, previous_count=1000)
        >>> result = check.run(df)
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
            max_drop_pct: Maximum allowed percentage drop (0.0-1.0)
            previous_count: Previous row count for comparison
        """
        self.min_rows = min_rows
        self.max_drop_pct = max_drop_pct
        self.previous_count = previous_count

    @property
    def name(self) -> str:
        """Return the check name."""
        return "volume"

    def run(self, df: pl.DataFrame) -> CheckResult:
        """Check if data volume is within bounds.

        TODO: Implement this method

        Steps:
        1. Get current row count
        2. Check if row_count < min_rows (fail if so)
        3. If previous_count and max_drop_pct are set:
           - Calculate drop_pct = (previous - current) / previous
           - Fail if drop_pct > max_drop_pct
        4. Return CheckResult
        """
        # Your code here
        pass


class BusinessRuleCheck:
    """Check that data satisfies a business rule.

    TODO: Implement this class (test_business_rule_violations, test_business_rule_failed_rows)

    The check should:
    1. Evaluate the Polars expression on the DataFrame
    2. Find rows where the expression is False or null
    3. Return failed_rows with indices of violating rows

    Example:
        >>> check = BusinessRuleCheck("discount_cap", pl.col("discount") <= 0.4)
        >>> result = check.run(df)
        >>> print(result.failed_rows)  # [2, 4] - indices of violating rows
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
        """Return the check name."""
        return f"rule:{self._name}"

    def run(self, df: pl.DataFrame) -> CheckResult:
        """Check if all rows satisfy the business rule.

        TODO: Implement this method

        Steps:
        1. Handle empty DataFrame (return passed=True)
        2. Evaluate self.expr on df: df.select(self.expr.alias("__check__"))
        3. Find violations: rows where __check__ is False or null
        4. Count violations and collect failed_rows indices
        5. Return CheckResult with passed=(violations == 0)
        """
        # Your code here
        pass


# ============================================================================
# Quality Gate (implement this)
# ============================================================================


class QualityGate:
    """A gate that runs multiple quality checks on data.

    TODO: Implement this class (test_gate_blocks_bad_batch, test_quarantine_separates_rows)

    The gate should:
    1. Run all checks
    2. For BLOCK: fail if any check fails
    3. For QUARANTINE: separate failing rows from clean rows

    Example:
        >>> gate = QualityGate([check1, check2], fail_action=FailAction.BLOCK)
        >>> result = gate.run(df)
        >>> if not result.passed:
        ...     print("Gate blocked the batch!")
    """

    def __init__(
        self,
        checks: list,  # List of check objects
        fail_action: FailAction = FailAction.BLOCK,
    ) -> None:
        """Initialize the quality gate.

        Args:
            checks: List of checks to run
            fail_action: Action to take when checks fail
        """
        self.checks = checks
        self.fail_action = fail_action

    def run(self, df: pl.DataFrame) -> GateResult:
        """Run all checks on the DataFrame.

        TODO: Implement this method

        Steps:
        1. Run each check and collect results into passed_checks and failed_checks
        2. If fail_action is BLOCK:
           - Return GateResult(passed=len(failed_checks)==0, ...)
        3. If fail_action is QUARANTINE:
           - Collect failed_rows from all failed checks
           - Build quarantine_reasons dict
           - Split df into clean_df and quarantine_df
           - Return GateResult with both DataFrames
        4. If fail_action is WARN:
           - Return GateResult(passed=True, ...)

        Returns:
            GateResult with pass/fail status and details
        """
        # Your code here
        pass
