"""Data quality gates and checks.

This module provides a framework for validating data quality before
it enters AI pipelines. Quality gates can block bad batches, quarantine
problematic rows, or warn about issues.

Key concepts:
- Check: A single validation rule (freshness, volume, schema, business rule)
- QualityGate: Combines multiple checks with configurable fail behavior
- GateResult: The outcome of running a gate on data
- FailAction: What to do when checks fail (block, quarantine, warn)

Example:
    >>> from aide.quality import QualityGate, FreshnessCheck, VolumeCheck
    >>> gate = QualityGate([
    ...     FreshnessCheck(max_age=timedelta(hours=24), timestamp_col="updated_at"),
    ...     VolumeCheck(min_rows=100, max_drop_pct=0.5),
    ... ])
    >>> result = gate.run(df)
    >>> if not result.passed:
    ...     print(f"Gate failed: {result.failed_checks}")
"""

from .checks import (
    BusinessRuleCheck,
    Check,
    FreshnessCheck,
    SchemaCheck,
    VolumeCheck,
)
from .gate import FailAction, GateResult, QualityGate

__all__ = [
    "Check",
    "FreshnessCheck",
    "VolumeCheck",
    "SchemaCheck",
    "BusinessRuleCheck",
    "QualityGate",
    "GateResult",
    "FailAction",
]
