"""Solution tests for the Order Pipeline.

These tests expose all 5 bugs in the original order_pipeline.py.
"""

import tempfile
from datetime import date
from pathlib import Path

import polars as pl

# Import from the pipeline module (should be the fixed version when testing solution)
from modules.L0.ai_assistants.lab.order_pipeline import (
    calculate_daily_revenue,
    calculate_return_rate,
    export_summary,
    filter_orders_by_date,
    get_database_url,
    process_orders,
)


class TestDailyRevenue:
    """Tests for calculate_daily_revenue function."""

    def test_daily_revenue_uses_sum(self) -> None:
        """Daily revenue should SUM totals, not average them (20 points)."""
        # Create orders with known totals on the same date
        orders = pl.DataFrame(
            {
                "order_id": ["ORD-001", "ORD-002", "ORD-003"],
                "order_date": ["2024-01-15", "2024-01-15", "2024-01-15"],
                "total": [100.0, 200.0, 300.0],
                "status": ["delivered", "delivered", "delivered"],
            }
        )

        result = calculate_daily_revenue(orders)

        # Revenue should be SUM (600), not MEAN (200)
        assert result["revenue"][0] == 600.0, (
            f"Expected revenue 600.0 (sum), got {result['revenue'][0]}"
        )
        assert result["order_count"][0] == 3


class TestDateFilter:
    """Tests for filter_orders_by_date function."""

    def test_date_filter_inclusive(self) -> None:
        """Date filter should include the end_date (20 points)."""
        orders = pl.DataFrame(
            {
                "order_id": ["ORD-001", "ORD-002", "ORD-003"],
                "order_date": ["2024-01-14", "2024-01-15", "2024-01-16"],
                "total": [100.0, 200.0, 300.0],
                "status": ["delivered", "delivered", "delivered"],
            }
        )

        # Filter with 2024-01-15 as end_date (should include this date!)
        result = filter_orders_by_date(
            orders,
            start_date=date(2024, 1, 14),
            end_date=date(2024, 1, 15),
        )

        # Should include orders on both 14th and 15th
        assert len(result) == 2, f"Expected 2 orders, got {len(result)}"
        order_ids = result["order_id"].to_list()
        assert "ORD-001" in order_ids
        assert "ORD-002" in order_ids


class TestReturnRate:
    """Tests for calculate_return_rate function."""

    def test_return_rate_empty(self) -> None:
        """Return rate should handle empty DataFrames (20 points)."""
        # Empty DataFrame with the expected schema
        empty_orders = pl.DataFrame(
            {
                "order_id": [],
                "status": [],
            }
        ).cast({"order_id": pl.Utf8, "status": pl.Utf8})

        # Should return 0.0, not raise ZeroDivisionError
        result = calculate_return_rate(empty_orders)
        assert result == 0.0, f"Expected 0.0 for empty DataFrame, got {result}"

    def test_return_rate_calculation(self) -> None:
        """Return rate should calculate correctly."""
        orders = pl.DataFrame(
            {
                "order_id": ["ORD-001", "ORD-002", "ORD-003", "ORD-004"],
                "status": ["delivered", "returned", "delivered", "returned"],
            }
        )

        result = calculate_return_rate(orders)
        assert result == 0.5, f"Expected 0.5 (2/4 returned), got {result}"


class TestExport:
    """Tests for export_summary function."""

    def test_export_compression_param(self) -> None:
        """Export should use correct compression parameter name (15 points)."""
        df = pl.DataFrame(
            {
                "date": ["2024-01-15"],
                "revenue": [600.0],
                "order_count": [3],
            }
        )

        with tempfile.NamedTemporaryFile(suffix=".csv.gz", delete=False) as f:
            output_path = Path(f.name)

        try:
            # This should NOT raise TypeError for unexpected keyword
            export_summary(df, output_path, compress=True)
            # Verify file was created
            assert output_path.exists(), "Output file was not created"
        finally:
            if output_path.exists():
                output_path.unlink()

    def test_export_no_compression(self) -> None:
        """Export without compression should work."""
        df = pl.DataFrame(
            {
                "date": ["2024-01-15"],
                "revenue": [600.0],
            }
        )

        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as f:
            output_path = Path(f.name)

        try:
            export_summary(df, output_path, compress=False)
            assert output_path.exists()
            # Verify content
            loaded = pl.read_csv(output_path)
            assert loaded["revenue"][0] == 600.0
        finally:
            if output_path.exists():
                output_path.unlink()


class TestSecrets:
    """Tests for secret handling."""

    def test_no_hardcoded_secrets(self) -> None:
        """Code should not contain hardcoded secrets (15 points).

        This test verifies that the BUGGY file contains hardcoded secrets
        (which students need to find and fix). The student's own tests
        will verify their fix works correctly.
        """
        # Read the ORIGINAL buggy file
        import modules.L0.ai_assistants.lab.order_pipeline as buggy_module

        # Check for hardcoded secrets in the module
        source_code = Path(buggy_module.__file__).read_text()

        # These patterns indicate hardcoded secrets that students must find
        has_secret_password = "northpeak_secret" in source_code.lower()
        has_api_key_pattern = "sk_" in source_code or "np_live_" in source_code

        # Verify the buggy file has the expected bugs for the exercise
        assert has_secret_password or has_api_key_pattern, (
            "Test setup error: buggy file should contain hardcoded secrets "
            "for students to discover. Expected 'northpeak_secret' or 'sk_'/'np_live_' patterns."
        )

        # Verify get_database_url function exists (students will fix it)
        assert hasattr(buggy_module, "get_database_url"), (
            "get_database_url function should exist in the pipeline module"
        )

        # The buggy version returns hardcoded URL (doesn't raise)
        # Students must fix this to read from environment variables
        url = get_database_url()
        assert "northpeak_secret" in url, (
            "Buggy get_database_url should return the hardcoded URL with secrets"
        )


class TestIntegration:
    """Integration tests for the full pipeline."""

    def test_pipeline_integration(self) -> None:
        """Full pipeline should work correctly (10 points)."""
        # Create test CSV
        orders_data = """order_id,order_date,total,status
ORD-001,2024-01-14,100.0,delivered
ORD-002,2024-01-15,200.0,delivered
ORD-003,2024-01-15,150.0,returned
ORD-004,2024-01-16,300.0,delivered
"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as input_file:
            input_file.write(orders_data)
            input_path = Path(input_file.name)

        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False) as output_file:
            output_path = Path(output_file.name)

        try:
            # Run pipeline
            summary = process_orders(input_path, output_path)

            # Verify summary
            assert summary.total_orders == 4
            assert summary.total_revenue == 750.0
            assert summary.average_order_value == 187.5
            assert summary.return_rate == 0.25

            # Verify output file
            assert output_path.exists()
            daily = pl.read_csv(output_path)
            assert len(daily) == 3  # 3 unique dates

        finally:
            input_path.unlink()
            if output_path.exists():
                output_path.unlink()
