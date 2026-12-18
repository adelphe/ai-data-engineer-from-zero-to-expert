"""Quality gate that combines multiple checks.

A QualityGate runs a collection of checks and determines what action
to take based on the results. Gates implement the "fail closed" principle:
when in doubt, block the data rather than let bad data through.

FailActions:
- BLOCK: Stop processing entirely if any check fails
- QUARANTINE: Continue processing but separate failing rows
- WARN: Log warnings but continue with all data

Example:
    >>> gate = QualityGate([
    ...     FreshnessCheck(max_age=timedelta(hours=24), timestamp_col="updated_at"),
    ...     VolumeCheck(min_rows=100),
    ...     BusinessRuleCheck("discount_cap", pl.col("discount") <= 0.4),
    ... ], fail_action=FailAction.BLOCK)
    >>>
    >>> result = gate.run(df)
    >>> if not result.passed:
    ...     raise DataQualityError(f"Gate failed: {result.failed_checks}")
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any

import polars as pl

from .checks import Check, CheckResult


class FailAction(Enum):
    """Action to take when quality checks fail."""

    BLOCK = "block"  # Stop processing entirely
    QUARANTINE = "quarantine"  # Separate failing rows, continue with good data
    WARN = "warn"  # Log warning but continue with all data


@dataclass
class GateResult:
    """Result of running a quality gate.

    Attributes:
        passed: Whether all checks passed (or none were blocking)
        failed_checks: List of check results that failed
        passed_checks: List of check results that passed
        quarantined_rows: Row indices that were quarantined (if QUARANTINE action)
        quarantine_reasons: Mapping of row index to list of check names that failed
        clean_df: DataFrame with quarantined rows removed (if QUARANTINE action)
        quarantine_df: DataFrame containing only quarantined rows
    """

    passed: bool
    failed_checks: list[CheckResult] = field(default_factory=list)
    passed_checks: list[CheckResult] = field(default_factory=list)
    quarantined_rows: list[int] = field(default_factory=list)
    quarantine_reasons: dict[int, list[str]] = field(default_factory=dict)
    clean_df: pl.DataFrame | None = None
    quarantine_df: pl.DataFrame | None = None

    @property
    def all_check_results(self) -> list[CheckResult]:
        """All check results, passed and failed."""
        return self.passed_checks + self.failed_checks

    def summary(self) -> dict[str, Any]:
        """Get a summary of the gate result."""
        return {
            "passed": self.passed,
            "total_checks": len(self.all_check_results),
            "failed_checks": len(self.failed_checks),
            "passed_checks": len(self.passed_checks),
            "quarantined_rows": len(self.quarantined_rows),
            "failed_check_names": [c.name for c in self.failed_checks],
        }


class QualityGate:
    """A gate that runs multiple quality checks on data.

    Quality gates enforce data quality by running a series of checks
    and taking action based on the results. The gate follows the
    "fail closed" principle: when checks fail, data is blocked or
    quarantined rather than silently passed through.

    Example:
        >>> gate = QualityGate([
        ...     FreshnessCheck(max_age=timedelta(hours=24), timestamp_col="updated_at"),
        ...     VolumeCheck(min_rows=100),
        ... ])
        >>> result = gate.run(df)
        >>> if not result.passed:
        ...     for check in result.failed_checks:
        ...         print(f"Failed: {check.name} - {check.message}")
    """

    def __init__(
        self,
        checks: list[Check],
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

        Args:
            df: Data to validate

        Returns:
            GateResult with pass/fail status and details
        """
        passed_checks: list[CheckResult] = []
        failed_checks: list[CheckResult] = []

        # Run all checks
        for check in self.checks:
            result = check.run(df)
            if result.passed:
                passed_checks.append(result)
            else:
                failed_checks.append(result)

        # Determine overall result based on fail action
        if self.fail_action == FailAction.BLOCK:
            # Any failure blocks the entire batch
            passed = len(failed_checks) == 0
            return GateResult(
                passed=passed,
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
                # Create mask for clean rows
                all_indices = set(range(len(df)))
                clean_indices = sorted(all_indices - set(quarantined_rows))

                clean_df = df[clean_indices] if clean_indices else pl.DataFrame()
                quarantine_df = df[quarantined_rows]
            else:
                clean_df = df
                quarantine_df = pl.DataFrame()

            # Gate passes if we have clean data to work with
            # (even if some rows were quarantined)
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
            # Always pass, just log warnings
            return GateResult(
                passed=True,
                failed_checks=failed_checks,
                passed_checks=passed_checks,
            )

    def add_check(self, check: Check) -> None:
        """Add a check to the gate."""
        self.checks.append(check)

    def remove_check(self, name: str) -> bool:
        """Remove a check by name. Returns True if found and removed."""
        for i, check in enumerate(self.checks):
            if check.name == name:
                self.checks.pop(i)
                return True
        return False
