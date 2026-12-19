"""Tests for module 1.4 — Data Quality & Contracts.

These tests verify that quality gates correctly block, quarantine,
or pass data based on freshness, volume, and business rule checks.
"""

from datetime import datetime, timedelta

import polars as pl


class TestFreshnessCheck:
    """Tests for the FreshnessCheck class (25 points total)."""

    def test_freshness_blocks_stale(self):
        """FreshnessCheck blocks data older than max_age (15 points)."""
        from modules.L1.quality.lab.quality_gate import FreshnessCheck

        # Data from 48 hours ago
        stale_time = datetime.now() - timedelta(hours=48)
        df = pl.DataFrame(
            {
                "id": [1, 2, 3],
                "updated_at": [stale_time, stale_time, stale_time],
            }
        )

        check = FreshnessCheck(
            max_age=timedelta(hours=24),
            timestamp_col="updated_at",
        )
        result = check.run(df)

        assert not result.passed, "FreshnessCheck should fail for stale data"
        assert "freshness" in result.name.lower(), "Check name should indicate freshness"

    def test_freshness_passes_fresh(self):
        """FreshnessCheck passes data within max_age (10 points)."""
        from modules.L1.quality.lab.quality_gate import FreshnessCheck

        # Fresh data from 1 hour ago
        fresh_time = datetime.now() - timedelta(hours=1)
        df = pl.DataFrame(
            {
                "id": [1, 2, 3],
                "updated_at": [fresh_time, fresh_time, fresh_time],
            }
        )

        check = FreshnessCheck(
            max_age=timedelta(hours=24),
            timestamp_col="updated_at",
        )
        result = check.run(df)

        assert result.passed, f"FreshnessCheck should pass for fresh data: {result.message}"


class TestVolumeCheck:
    """Tests for the VolumeCheck class (20 points total)."""

    def test_volume_blocks_low_count(self):
        """VolumeCheck blocks when row count is below minimum (10 points)."""
        from modules.L1.quality.lab.quality_gate import VolumeCheck

        df = pl.DataFrame({"id": [1, 2, 3]})  # Only 3 rows

        check = VolumeCheck(min_rows=100)
        result = check.run(df)

        assert not result.passed, "VolumeCheck should fail when rows < min_rows"
        assert "volume" in result.name.lower(), "Check name should indicate volume"

    def test_volume_blocks_drop(self):
        """VolumeCheck blocks when row count drops too much (10 points)."""
        from modules.L1.quality.lab.quality_gate import VolumeCheck

        df = pl.DataFrame({"id": list(range(40))})  # 40 rows, 60% drop from 100

        check = VolumeCheck(min_rows=1, max_drop_pct=0.5, previous_count=100)
        result = check.run(df)

        assert not result.passed, "VolumeCheck should fail when drop > max_drop_pct"


class TestBusinessRuleCheck:
    """Tests for the BusinessRuleCheck class (25 points total)."""

    def test_business_rule_violations(self):
        """BusinessRuleCheck identifies rows that violate the rule (15 points)."""
        from modules.L1.quality.lab.quality_gate import BusinessRuleCheck

        df = pl.DataFrame(
            {
                "id": [1, 2, 3, 4, 5],
                "discount": [0.1, 0.2, 0.5, 0.3, 0.6],  # 0.5 and 0.6 violate
            }
        )

        check = BusinessRuleCheck(
            name="discount_cap",
            expr=pl.col("discount") <= 0.4,
        )
        result = check.run(df)

        assert not result.passed, "BusinessRuleCheck should fail when rules are violated"
        assert result.details.get("violations", 0) == 2, "Should identify 2 violations"

    def test_business_rule_failed_rows(self):
        """BusinessRuleCheck returns indices of failing rows (10 points)."""
        from modules.L1.quality.lab.quality_gate import BusinessRuleCheck

        df = pl.DataFrame(
            {
                "order_date": ["2024-01-01", "2024-01-02", "2024-01-03"],
                "delivery_date": ["2024-01-05", "2023-12-01", "2024-01-10"],  # Row 1 is bad
            }
        ).with_columns(
            [
                pl.col("order_date").str.to_date(),
                pl.col("delivery_date").str.to_date(),
            ]
        )

        check = BusinessRuleCheck(
            name="delivery_after_order",
            expr=pl.col("delivery_date") >= pl.col("order_date"),
        )
        result = check.run(df)

        assert not result.passed
        assert result.failed_rows is not None, "failed_rows should be set"
        assert 1 in result.failed_rows, "Row index 1 should be in failed_rows"


class TestQualityGate:
    """Tests for the QualityGate class (30 points total)."""

    def test_gate_blocks_bad_batch(self):
        """Gate blocks entire batch when any check fails with BLOCK action (15 points)."""
        from modules.L1.quality.lab.quality_gate import (
            BusinessRuleCheck,
            FailAction,
            QualityGate,
            VolumeCheck,
        )

        df = pl.DataFrame(
            {
                "id": list(range(50)),  # Enough rows
                "discount": [0.1] * 45 + [0.9] * 5,  # 5 violations
            }
        )

        gate = QualityGate(
            checks=[
                VolumeCheck(min_rows=10),  # This passes
                BusinessRuleCheck("discount_cap", pl.col("discount") <= 0.4),  # This fails
            ],
            fail_action=FailAction.BLOCK,
        )
        result = gate.run(df)

        assert not result.passed, "Gate should block when any check fails"
        assert len(result.failed_checks) == 1, "One check should have failed"
        assert len(result.passed_checks) == 1, "One check should have passed"

    def test_quarantine_separates_rows(self):
        """Gate quarantines failing rows and passes clean rows (15 points)."""
        from modules.L1.quality.lab.quality_gate import (
            BusinessRuleCheck,
            FailAction,
            QualityGate,
        )

        df = pl.DataFrame(
            {
                "id": [1, 2, 3, 4, 5],
                "discount": [0.1, 0.9, 0.2, 0.8, 0.3],  # Rows 1, 3 violate (indices 1, 3)
            }
        )

        gate = QualityGate(
            checks=[
                BusinessRuleCheck("discount_cap", pl.col("discount") <= 0.4),
            ],
            fail_action=FailAction.QUARANTINE,
        )
        result = gate.run(df)

        # With quarantine, gate passes if we have clean data
        assert result.passed, "Gate should pass with QUARANTINE when clean data exists"
        assert result.clean_df is not None, "clean_df should be set"
        assert result.quarantine_df is not None, "quarantine_df should be set"
        assert len(result.clean_df) == 3, "Should have 3 clean rows"
        assert len(result.quarantine_df) == 2, "Should have 2 quarantined rows"
        assert len(result.quarantine_reasons) == 2, "Should have reasons for 2 rows"


class TestIntegration:
    """Integration tests combining multiple checks."""

    def test_multiple_checks_all_must_pass(self):
        """All checks must pass for gate to pass."""
        from modules.L1.quality.lab.quality_gate import (
            BusinessRuleCheck,
            FailAction,
            FreshnessCheck,
            QualityGate,
            VolumeCheck,
        )

        fresh_time = datetime.now() - timedelta(hours=1)
        df = pl.DataFrame(
            {
                "id": list(range(100)),
                "updated_at": [fresh_time] * 100,
                "discount": [0.1] * 100,
            }
        )

        gate = QualityGate(
            checks=[
                FreshnessCheck(max_age=timedelta(hours=24), timestamp_col="updated_at"),
                VolumeCheck(min_rows=50),
                BusinessRuleCheck("discount_cap", pl.col("discount") <= 0.4),
            ],
            fail_action=FailAction.BLOCK,
        )
        result = gate.run(df)

        assert result.passed, "Gate should pass when all checks pass"
        assert len(result.passed_checks) == 3, "All 3 checks should pass"
        assert len(result.failed_checks) == 0, "No checks should fail"
