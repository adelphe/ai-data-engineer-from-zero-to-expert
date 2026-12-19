"""Tests for the Order Pipeline.

Your task is to write tests that expose the 5 bugs in order_pipeline.py.
Each test should:
1. Set up test data that triggers the bug
2. Call the buggy function
3. Assert the expected (correct) behavior
4. The test will FAIL until you fix the bug in order_pipeline.py

Point values:
- test_daily_revenue_uses_sum: 20 points
- test_date_filter_inclusive: 20 points
- test_return_rate_empty: 20 points
- test_export_compression_param: 15 points
- test_no_hardcoded_secrets: 15 points
- test_pipeline_integration: 10 points
Total: 100 points
"""


class TestDailyRevenue:
    """Tests for calculate_daily_revenue function."""

    def test_daily_revenue_uses_sum(self) -> None:
        """Daily revenue should SUM totals, not average them (20 points).

        BUG #1: The function uses mean() instead of sum().
        Your test should create orders with known totals and verify
        the daily revenue is the SUM, not the AVERAGE.
        """
        # TODO: Write test that exposes Bug #1
        # Test: test_daily_revenue_uses_sum
        #
        # Steps:
        # 1. Create a DataFrame with multiple orders on the same date
        #    with known totals (e.g., [100, 200, 300])
        # 2. Call calculate_daily_revenue
        # 3. Assert that revenue equals SUM (600), not MEAN (200)
        raise NotImplementedError("Write a test that exposes the sum vs mean bug")


class TestDateFilter:
    """Tests for filter_orders_by_date function."""

    def test_date_filter_inclusive(self) -> None:
        """Date filter should include the end_date (20 points).

        BUG #2: The function uses < instead of <= for end_date.
        Your test should verify that orders ON the end_date are included.
        """
        # TODO: Write test that exposes Bug #2
        # Test: test_date_filter_inclusive
        #
        # Steps:
        # 1. Create orders including one exactly on the end_date
        # 2. Filter with that date as end_date
        # 3. Assert the order on end_date is included
        raise NotImplementedError("Write a test that exposes the inclusive date bug")


class TestReturnRate:
    """Tests for calculate_return_rate function."""

    def test_return_rate_empty(self) -> None:
        """Return rate should handle empty DataFrames (20 points).

        BUG #3: The function divides by zero with an empty DataFrame.
        Your test should verify it handles empty input gracefully.
        """
        # TODO: Write test that exposes Bug #3
        # Test: test_return_rate_empty
        #
        # Steps:
        # 1. Create an empty DataFrame with the expected schema
        # 2. Call calculate_return_rate
        # 3. Assert it returns 0.0 (or doesn't raise ZeroDivisionError)
        raise NotImplementedError("Write a test that exposes the empty DataFrame bug")


class TestExport:
    """Tests for export_summary function."""

    def test_export_compression_param(self) -> None:
        """Export should use correct compression parameter name (15 points).

        BUG #4: The function uses 'compress' instead of 'compression'.
        Your test should verify the function works with compression=True.
        """
        # TODO: Write test that exposes Bug #4
        # Test: test_export_compression_param
        #
        # Steps:
        # 1. Create a simple DataFrame
        # 2. Try to export with compress=True
        # 3. Assert it doesn't raise an error (TypeError for unexpected keyword)
        raise NotImplementedError("Write a test that exposes the compression param bug")


class TestSecrets:
    """Tests for secret handling."""

    def test_no_hardcoded_secrets(self) -> None:
        """Code should not contain hardcoded secrets (15 points).

        BUG #5: DATABASE_URL and API_KEY are hardcoded in the source.
        Your test should verify no secrets are exposed in the code.
        """
        # TODO: Write test that exposes Bug #5
        # Test: test_no_hardcoded_secrets
        #
        # Steps:
        # 1. Check that DATABASE_URL doesn't contain a password
        # 2. Check that API_KEY doesn't look like a real key
        # 3. Or verify these are loaded from environment variables
        raise NotImplementedError("Write a test that exposes the hardcoded secrets")


class TestIntegration:
    """Integration tests for the full pipeline."""

    def test_pipeline_integration(self) -> None:
        """Full pipeline should work correctly (10 points).

        This test verifies the pipeline works end-to-end after all bugs are fixed.
        """
        # TODO: Write an integration test
        # Test: test_pipeline_integration
        #
        # Steps:
        # 1. Create a temporary CSV with test orders
        # 2. Run process_orders
        # 3. Verify the output is correct
        raise NotImplementedError("Write an integration test for the pipeline")
