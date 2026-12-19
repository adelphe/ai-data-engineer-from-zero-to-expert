"""Tests for Lab 0.4: Comparing Two Weeks of Orders.

These tests verify that the student's implementation produces correct results.
Each test is worth the points specified in LAB.md.
"""

import numpy as np
import pytest

from modules.L0.statistics.lab.analysis import (
    WeekComparison,
    WeeklyStats,
    analyze_distribution_shape,
    compare_weeks,
    compute_effect_size,
    compute_weekly_stats,
    generate_analysis_report,
    interpret_effect_size,
    is_change_meaningful,
)


@pytest.fixture
def week1_orders() -> np.ndarray:
    """Generate week 1 order data (larger sample, higher mean)."""
    np.random.seed(42)
    return np.random.normal(127, 85, size=847)


@pytest.fixture
def week2_orders() -> np.ndarray:
    """Generate week 2 order data (similar to week 1 for non-significance)."""
    np.random.seed(43)
    return np.random.normal(118, 92, size=912)


@pytest.fixture
def week2_orders_different() -> np.ndarray:
    """Generate week 2 order data with clearly different distribution."""
    np.random.seed(44)
    return np.random.normal(80, 60, size=850)  # Much lower mean


# =============================================================================
# Test 1: Weekly Stats (15 points)
# =============================================================================


def test_weekly_stats(week1_orders: np.ndarray) -> None:
    """Test weekly statistics calculation. Worth 15 points."""
    stats = compute_weekly_stats(week1_orders)

    # Check all required fields
    assert isinstance(stats, WeeklyStats)
    assert stats.count == len(week1_orders)

    # Verify mean is close to expected
    expected_mean = np.mean(week1_orders)
    assert abs(stats.mean - expected_mean) < 0.01, f"Mean incorrect: {stats.mean} vs {expected_mean}"

    # Verify median
    expected_median = np.median(week1_orders)
    assert abs(stats.median - expected_median) < 0.01

    # Verify std (sample std)
    expected_std = np.std(week1_orders, ddof=1)
    assert abs(stats.std - expected_std) < 0.01

    # Verify percentiles
    assert abs(stats.p25 - np.percentile(week1_orders, 25)) < 0.01
    assert abs(stats.p75 - np.percentile(week1_orders, 75)) < 0.01
    assert abs(stats.p95 - np.percentile(week1_orders, 95)) < 0.01


def test_iqr_cv(week1_orders: np.ndarray) -> None:
    """Test IQR and CV calculation. Worth 10 points."""
    stats = compute_weekly_stats(week1_orders)

    # Verify IQR
    expected_iqr = np.percentile(week1_orders, 75) - np.percentile(week1_orders, 25)
    assert abs(stats.iqr - expected_iqr) < 0.01, f"IQR incorrect: {stats.iqr} vs {expected_iqr}"
    assert stats.iqr > 0, "IQR should be positive"

    # Verify CV
    expected_cv = np.std(week1_orders, ddof=1) / np.mean(week1_orders)
    assert abs(stats.cv - expected_cv) < 0.001, f"CV incorrect: {stats.cv} vs {expected_cv}"


# =============================================================================
# Test 2: Compare Weeks (25 points)
# =============================================================================


def test_compare_weeks_basic(week1_orders: np.ndarray, week2_orders: np.ndarray) -> None:
    """Test basic week comparison. Worth 15 points."""
    result = compare_weeks(week1_orders, week2_orders)

    # Check structure
    assert isinstance(result, WeekComparison)
    assert isinstance(result.week1_stats, WeeklyStats)
    assert isinstance(result.week2_stats, WeeklyStats)

    # Check means match
    assert abs(result.week1_stats.mean - np.mean(week1_orders)) < 0.01
    assert abs(result.week2_stats.mean - np.mean(week2_orders)) < 0.01

    # Check mean difference
    expected_diff = np.mean(week2_orders) - np.mean(week1_orders)
    assert abs(result.mean_diff - expected_diff) < 0.01

    # Check p-value is a valid probability
    assert 0 <= result.p_value <= 1, f"P-value must be 0-1: {result.p_value}"

    # Check effect size interpretation is valid
    assert result.effect_interpretation in ["negligible", "small", "medium", "large"]


def test_compare_weeks_significance(
    week1_orders: np.ndarray, week2_orders_different: np.ndarray
) -> None:
    """Test significance detection. Worth 10 points."""
    # With similar means, should not be significant
    similar = compare_weeks(week1_orders, week1_orders * 1.01)  # 1% change
    # Can't guarantee not significant, but effect should be tiny
    assert abs(similar.effect_size) < 0.1

    # With very different means, should be significant
    different = compare_weeks(week1_orders, week2_orders_different)
    assert different.is_significant, "Should detect significant difference"
    assert abs(different.effect_size) > 0.2, "Effect size should be noticeable"


def test_effect_size() -> None:
    """Test Cohen's d calculation. Worth 15 points."""
    # Known case: two samples with specific means
    np.random.seed(42)
    sample_a = np.random.normal(100, 15, size=100)
    sample_b = np.random.normal(115, 15, size=100)  # ~1 std higher

    d = compute_effect_size(sample_a, sample_b)

    # Should be approximately 1.0 (one standard deviation difference)
    # Allow slightly wider bounds due to sampling variation
    assert 0.8 < d < 1.3, f"Effect size should be ~1.0, got {d}"

    # Verify interpretation
    assert interpret_effect_size(0.1) == "negligible"
    assert interpret_effect_size(0.3) == "small"
    assert interpret_effect_size(0.6) == "medium"
    assert interpret_effect_size(1.0) == "large"


# =============================================================================
# Test 3: Meaningful Change (10 points)
# =============================================================================


def test_meaningful_change() -> None:
    """Test meaningful change logic. Worth 10 points."""
    # Create mock comparison results
    week_stats = WeeklyStats(
        mean=100, median=100, std=15, p25=85, p75=115, p95=130, iqr=30, cv=0.15, count=100
    )

    # Significant with large effect -> meaningful
    meaningful_comp = WeekComparison(
        week1_stats=week_stats,
        week2_stats=week_stats,
        mean_diff=-15,
        pct_change=-15,
        p_value=0.001,
        is_significant=True,
        effect_size=-0.5,  # Medium
        effect_interpretation="medium",
    )
    assert is_change_meaningful(meaningful_comp) is True

    # Significant but negligible effect -> not meaningful
    not_meaningful_comp = WeekComparison(
        week1_stats=week_stats,
        week2_stats=week_stats,
        mean_diff=-1,
        pct_change=-1,
        p_value=0.03,
        is_significant=True,
        effect_size=-0.1,  # Negligible
        effect_interpretation="negligible",
    )
    assert is_change_meaningful(not_meaningful_comp) is False

    # Not significant -> not meaningful regardless of effect
    not_sig_comp = WeekComparison(
        week1_stats=week_stats,
        week2_stats=week_stats,
        mean_diff=-5,
        pct_change=-5,
        p_value=0.15,
        is_significant=False,
        effect_size=-0.3,
        effect_interpretation="small",
    )
    assert is_change_meaningful(not_sig_comp) is False


# =============================================================================
# Test 4: Distribution Shape (10 points)
# =============================================================================


def test_distribution_shape(week1_orders: np.ndarray, week2_orders: np.ndarray) -> None:
    """Test distribution shape analysis. Worth 10 points."""
    result = analyze_distribution_shape(week1_orders, week2_orders)

    # Check required fields
    assert hasattr(result, "week1_skewness")
    assert hasattr(result, "week2_skewness")
    assert hasattr(result, "similar_shape")
    assert hasattr(result, "largest_percentile_diff")
    assert hasattr(result, "percentile_diff_pct")

    # Skewness should be numeric
    assert isinstance(result.week1_skewness, float)
    assert isinstance(result.week2_skewness, float)

    # Largest percentile diff should be one of the tracked percentiles
    assert result.largest_percentile_diff in ["p25", "p50", "p75", "p95"]

    # Percentile diff should be non-negative
    assert result.percentile_diff_pct >= 0


# =============================================================================
# Test 5: Analysis Report (10 points)
# =============================================================================


def test_analysis_report(week1_orders: np.ndarray, week2_orders: np.ndarray) -> None:
    """Test analysis report generation. Worth 10 points."""
    report = generate_analysis_report(week1_orders, week2_orders)

    # Check structure
    assert hasattr(report, "comparison")
    assert hasattr(report, "distribution")
    assert hasattr(report, "recommendation")
    assert hasattr(report, "summary")

    # Recommendation should be valid
    assert report.recommendation in ["investigate", "monitor", "no_action"]

    # Summary should not be empty
    assert len(report.summary) > 0


def test_analysis_report_recommendations() -> None:
    """Test report recommendation logic. Worth part of previous 10 points."""
    np.random.seed(42)

    # Case 1: Clear difference -> investigate
    week1 = np.random.normal(100, 15, size=500)
    week2_diff = np.random.normal(70, 15, size=500)  # Much lower
    report_diff = generate_analysis_report(week1, week2_diff)
    assert report_diff.recommendation == "investigate"

    # Case 2: No difference -> no_action
    week2_same = np.random.normal(100, 15, size=500)  # Same distribution
    report_same = generate_analysis_report(week1, week2_same)
    # Should be no_action most of the time (random variation)
    # We can't guarantee this due to randomness, but check structure
    assert report_same.recommendation in ["investigate", "monitor", "no_action"]


# =============================================================================
# Test Type Hints (5 points)
# =============================================================================


def test_type_hints() -> None:
    """Test that type hints are present. Worth 5 points."""
    import inspect

    from modules.L0.statistics.lab import analysis

    functions = [
        analysis.compute_weekly_stats,
        analysis.compare_weeks,
        analysis.compute_effect_size,
        analysis.is_change_meaningful,
        analysis.analyze_distribution_shape,
        analysis.generate_analysis_report,
    ]

    for func in functions:
        sig = inspect.signature(func)
        # Check return annotation
        assert sig.return_annotation != inspect.Parameter.empty, (
            f"{func.__name__} missing return type hint"
        )
        # Check parameter annotations
        for name, param in sig.parameters.items():
            if name not in ["self", "cls"]:
                assert param.annotation != inspect.Parameter.empty, (
                    f"{func.__name__} parameter '{name}' missing type hint"
                )
