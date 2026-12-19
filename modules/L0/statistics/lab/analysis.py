"""Lab 0.4: Comparing Two Weeks of Orders.

Implement analysis functions to determine whether observed
differences in order data are statistically significant.
"""

from dataclasses import dataclass
from typing import Literal

import numpy as np


@dataclass
class WeeklyStats:
    """Statistics for one week of data."""

    mean: float
    median: float
    std: float
    p25: float
    p75: float
    p95: float
    iqr: float
    cv: float  # coefficient of variation
    count: int


@dataclass
class WeekComparison:
    """Results of comparing two weeks."""

    week1_stats: WeeklyStats
    week2_stats: WeeklyStats
    mean_diff: float
    pct_change: float
    p_value: float
    is_significant: bool
    effect_size: float  # Cohen's d
    effect_interpretation: str


@dataclass
class DistributionShape:
    """Analysis of distribution shape."""

    week1_skewness: float
    week2_skewness: float
    similar_shape: bool
    largest_percentile_diff: str  # e.g., "p95"
    percentile_diff_pct: float


@dataclass
class AnalysisReport:
    """Complete analysis report."""

    comparison: WeekComparison
    distribution: DistributionShape
    recommendation: Literal["investigate", "monitor", "no_action"]
    summary: str


# =============================================================================
# Task 1: Compute Descriptive Statistics
# =============================================================================


def compute_weekly_stats(orders: np.ndarray) -> WeeklyStats:
    """Compute comprehensive statistics for a week of order values.

    Args:
        orders: Array of order values (totals in euros).

    Returns:
        WeeklyStats with all computed statistics.
    """
    # TODO: Implement this function
    # Hint: Use np.mean, np.std, np.percentile
    # Test: test_weekly_stats
    raise NotImplementedError("Implement compute_weekly_stats")


# =============================================================================
# Task 2: Compare Two Weeks
# =============================================================================


def compare_weeks(week1: np.ndarray, week2: np.ndarray, alpha: float = 0.05) -> WeekComparison:
    """Compare two weeks of order data.

    Args:
        week1: Order values from week 1.
        week2: Order values from week 2.
        alpha: Significance level (default 0.05).

    Returns:
        WeekComparison with test results and effect size.
    """
    # TODO: Implement this function
    # Use scipy.stats.ttest_ind with equal_var=False for Welch's t-test
    # Calculate Cohen's d for effect size
    # Test: test_compare_weeks_basic, test_compare_weeks_significance
    raise NotImplementedError("Implement compare_weeks")


def compute_effect_size(sample_a: np.ndarray, sample_b: np.ndarray) -> float:
    """Compute Cohen's d effect size.

    Cohen's d = (mean_b - mean_a) / pooled_std

    Args:
        sample_a: First sample.
        sample_b: Second sample.

    Returns:
        Cohen's d (positive means B > A).
    """
    # TODO: Implement this function
    # Test: test_effect_size
    raise NotImplementedError("Implement compute_effect_size")


def interpret_effect_size(d: float) -> str:
    """Interpret Cohen's d effect size.

    Returns one of: "negligible", "small", "medium", "large"
    Based on conventions: |d| < 0.2 negligible, < 0.5 small, < 0.8 medium, else large
    """
    # TODO: Implement this function
    raise NotImplementedError("Implement interpret_effect_size")


# =============================================================================
# Task 3: Determine If Change Is Meaningful
# =============================================================================


def is_change_meaningful(comparison: WeekComparison) -> bool:
    """Determine if a change is both significant AND practically important.

    A change is meaningful only if:
    - It's statistically significant (p < alpha)
    - AND the effect size is at least "small" (|d| >= 0.2)

    Args:
        comparison: WeekComparison result.

    Returns:
        True if the change is meaningful.
    """
    # TODO: Implement this function
    # Test: test_meaningful_change
    raise NotImplementedError("Implement is_change_meaningful")


# =============================================================================
# Task 4: Analyze Distribution Shape
# =============================================================================


def analyze_distribution_shape(week1: np.ndarray, week2: np.ndarray) -> DistributionShape:
    """Analyze the shape of both distributions.

    Args:
        week1: Order values from week 1.
        week2: Order values from week 2.

    Returns:
        DistributionShape with skewness and shape comparison.
    """
    # TODO: Implement this function
    # Use scipy.stats.skew for skewness
    # Compare percentile differences to find largest gap
    # Test: test_distribution_shape
    raise NotImplementedError("Implement analyze_distribution_shape")


# =============================================================================
# Task 5: Generate Analysis Report
# =============================================================================


def generate_analysis_report(week1: np.ndarray, week2: np.ndarray) -> AnalysisReport:
    """Generate a complete analysis report.

    Recommendation rules:
    - "investigate": significant AND effect >= small (|d| >= 0.2)
    - "monitor": significant BUT effect < small
    - "no_action": not significant

    Args:
        week1: Order values from week 1.
        week2: Order values from week 2.

    Returns:
        AnalysisReport with comparison, distribution analysis, and recommendation.
    """
    # TODO: Implement this function
    # Combine all previous functions
    # Test: test_analysis_report
    raise NotImplementedError("Implement generate_analysis_report")
