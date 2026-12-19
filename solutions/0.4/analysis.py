"""Solution for Lab 0.4: Comparing Two Weeks of Orders.

This is the reference implementation. Students implement their own
version in modules/L0/statistics/lab/analysis.py.
"""

from dataclasses import dataclass
from typing import Literal

import numpy as np
from scipy import stats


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
    """Compute comprehensive statistics for a week of order values."""
    orders = np.asarray(orders)

    mean = float(np.mean(orders))
    median = float(np.median(orders))
    std = float(np.std(orders, ddof=1))  # Sample std

    p25 = float(np.percentile(orders, 25))
    p75 = float(np.percentile(orders, 75))
    p95 = float(np.percentile(orders, 95))

    iqr = p75 - p25
    cv = std / mean if mean != 0 else float("inf")

    return WeeklyStats(
        mean=mean,
        median=median,
        std=std,
        p25=p25,
        p75=p75,
        p95=p95,
        iqr=iqr,
        cv=cv,
        count=len(orders),
    )


# =============================================================================
# Task 2: Compare Two Weeks
# =============================================================================


def compute_effect_size(sample_a: np.ndarray, sample_b: np.ndarray) -> float:
    """Compute Cohen's d effect size."""
    sample_a = np.asarray(sample_a)
    sample_b = np.asarray(sample_b)

    mean_diff = np.mean(sample_b) - np.mean(sample_a)

    # Pooled standard deviation
    n_a = len(sample_a)
    n_b = len(sample_b)
    var_a = np.var(sample_a, ddof=1)
    var_b = np.var(sample_b, ddof=1)

    pooled_std = np.sqrt(((n_a - 1) * var_a + (n_b - 1) * var_b) / (n_a + n_b - 2))

    if pooled_std == 0:
        return 0.0 if mean_diff == 0 else float("inf")

    return float(mean_diff / pooled_std)


def interpret_effect_size(d: float) -> str:
    """Interpret Cohen's d effect size."""
    abs_d = abs(d)
    if abs_d < 0.2:
        return "negligible"
    elif abs_d < 0.5:
        return "small"
    elif abs_d < 0.8:
        return "medium"
    else:
        return "large"


def compare_weeks(week1: np.ndarray, week2: np.ndarray, alpha: float = 0.05) -> WeekComparison:
    """Compare two weeks of order data."""
    week1 = np.asarray(week1)
    week2 = np.asarray(week2)

    # Compute stats for each week
    week1_stats = compute_weekly_stats(week1)
    week2_stats = compute_weekly_stats(week2)

    # Welch's t-test
    _statistic, p_value = stats.ttest_ind(week1, week2, equal_var=False)

    # Effect size
    effect_size = compute_effect_size(week1, week2)
    effect_interpretation = interpret_effect_size(effect_size)

    # Changes
    mean_diff = week2_stats.mean - week1_stats.mean
    pct_change = (mean_diff / week1_stats.mean * 100) if week1_stats.mean != 0 else float("inf")

    return WeekComparison(
        week1_stats=week1_stats,
        week2_stats=week2_stats,
        mean_diff=mean_diff,
        pct_change=pct_change,
        p_value=float(p_value),
        is_significant=p_value < alpha,
        effect_size=effect_size,
        effect_interpretation=effect_interpretation,
    )


# =============================================================================
# Task 3: Determine If Change Is Meaningful
# =============================================================================


def is_change_meaningful(comparison: WeekComparison) -> bool:
    """Determine if a change is both significant AND practically important."""
    return comparison.is_significant and abs(comparison.effect_size) >= 0.2


# =============================================================================
# Task 4: Analyze Distribution Shape
# =============================================================================


def analyze_distribution_shape(week1: np.ndarray, week2: np.ndarray) -> DistributionShape:
    """Analyze the shape of both distributions."""
    week1 = np.asarray(week1)
    week2 = np.asarray(week2)

    # Calculate skewness
    week1_skewness = float(stats.skew(week1))
    week2_skewness = float(stats.skew(week2))

    # Similar shape if skewness difference is small
    similar_shape = abs(week1_skewness - week2_skewness) < 0.5

    # Find largest percentile difference
    percentiles = [25, 50, 75, 95]
    percentile_names = ["p25", "p50", "p75", "p95"]

    largest_diff = 0.0
    largest_name = "p50"

    for p, name in zip(percentiles, percentile_names):
        p1 = np.percentile(week1, p)
        p2 = np.percentile(week2, p)
        if p1 != 0:
            diff_pct = abs((p2 - p1) / p1 * 100)
            if diff_pct > largest_diff:
                largest_diff = diff_pct
                largest_name = name

    return DistributionShape(
        week1_skewness=week1_skewness,
        week2_skewness=week2_skewness,
        similar_shape=similar_shape,
        largest_percentile_diff=largest_name,
        percentile_diff_pct=largest_diff,
    )


# =============================================================================
# Task 5: Generate Analysis Report
# =============================================================================


def generate_analysis_report(week1: np.ndarray, week2: np.ndarray) -> AnalysisReport:
    """Generate a complete analysis report."""
    comparison = compare_weeks(week1, week2)
    distribution = analyze_distribution_shape(week1, week2)

    # Determine recommendation
    if comparison.is_significant and abs(comparison.effect_size) >= 0.2:
        recommendation: Literal["investigate", "monitor", "no_action"] = "investigate"
        summary = (
            f"Statistically significant change ({comparison.pct_change:+.1f}%) "
            f"with {comparison.effect_interpretation} effect size. "
            f"Recommend investigation."
        )
    elif comparison.is_significant:
        recommendation = "monitor"
        summary = (
            f"Statistically significant but negligible effect "
            f"(d={comparison.effect_size:.2f}). "
            f"Continue monitoring but no immediate action needed."
        )
    else:
        recommendation = "no_action"
        summary = (
            f"Change ({comparison.pct_change:+.1f}%) is not statistically significant "
            f"(p={comparison.p_value:.3f}). "
            f"Likely random variation; no action needed."
        )

    return AnalysisReport(
        comparison=comparison,
        distribution=distribution,
        recommendation=recommendation,
        summary=summary,
    )
